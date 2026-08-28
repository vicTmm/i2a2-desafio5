from __future__ import annotations

import csv
import io
import json
from html import escape
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pydantic import ValidationError

from crew_orchestrator import run_insurance_pipeline
from domain import (
    DEFAULT_HORIZON_DAYS,
    SUPPORTED_HORIZONS,
    Customer,
    CustomerList,
    DataSource,
    PipelineResult,
    RiskLevel,
    mask_phone,
)
from notifications import CHANNELS, simulate_notification_delivery
from tools.scenario_tool import SCENARIOS
from tools.weather_tool import WeatherServiceError
from ui_theme import theme_css


load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
SESSION_SCHEMA_VERSION = 3

st.set_page_config(page_title="Clima Seguro", page_icon="◌", layout="wide")
st.markdown(theme_css(), unsafe_allow_html=True)

if st.session_state.get("schema_version") != SESSION_SCHEMA_VERSION:
    for stale_key in (
        "analysis_results",
        "analysis_errors",
        "analysis_source",
        "analysis_horizon",
        "notification_history",
    ):
        st.session_state.pop(stale_key, None)
    st.session_state.schema_version = SESSION_SCHEMA_VERSION


@st.cache_data
def load_customers(schema_version: int = SESSION_SCHEMA_VERSION) -> list[Customer]:
    del schema_version  # The value is part of the cache key.
    with (BASE_DIR / "data" / "customers.json").open(encoding="utf-8") as file:
        return CustomerList.from_json_data(json.load(file)).customers


def customer_table(customers: list[Customer]) -> str:
    rows = "".join(
        "<tr>"
        f"<td>{escape(customer.nome)}</td>"
        f"<td>{escape(customer.cidade)}</td>"
        f"<td>{escape(customer.tipo_seguro)}</td>"
        f"<td>{escape(customer.preferred_channel or 'Não informado')}</td>"
        f"<td>{escape(mask_phone(customer.telefone))}</td>"
        "</tr>"
        for customer in customers
    )
    return (
        '<div class="customer-table-wrap"><table class="customer-table">'
        "<thead><tr><th>Cliente</th><th>Cidade</th><th>Seguro</th><th>Canal preferencial</th><th>Telefone</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )


def notification_history_csv(history: list[dict]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["operação", "data_hora", "cliente", "canal", "destinatário", "status", "motivo_falha"])
    for item in history:
        writer.writerow(
            [
                item["operation_id"],
                item["created_at"].isoformat(),
                item["customer_name"],
                item["channel"],
                item["recipient"],
                item["status"],
                item.get("failure_reason") or "",
            ]
        )
    return output.getvalue()


def show_result(result: PipelineResult) -> None:
    level_styles = {
        RiskLevel.BAIXO: ("Baixo", "risk-low"),
        RiskLevel.MEDIO: ("Médio", "risk-medium"),
        RiskLevel.ALTO: ("Alto", "risk-high"),
    }
    label, css_class = level_styles[result.risk.level]
    max_rain = max(day.precipitation_mm for day in result.forecast.days)
    max_wind = max(day.max_wind_kmh for day in result.forecast.days)

    with st.container(border=True):
        header, risk_column = st.columns([4, 1])
        with header:
            st.subheader(result.customer.nome)
            st.caption(f"{result.customer.cidade} · {result.customer.tipo_seguro}")
            if result.customer.policy_number or result.customer.preferred_channel:
                st.caption(
                    f"Apólice: {result.customer.policy_number or 'não informada'} · "
                    f"canal preferencial: {result.customer.preferred_channel or 'não informado'}"
                )
        with risk_column:
            st.markdown(f'<p class="{css_class}">Risco {label}</p>', unsafe_allow_html=True)

        rain, wind, horizon = st.columns(3)
        rain.metric("Chuva máxima", f"{max_rain:.1f} mm")
        wind.metric("Vento máximo", f"{max_wind:.1f} km/h")
        horizon.metric(
            "Período analisado",
            f"{len(result.forecast.days)} dias",
            help="Quantidade de dias da previsão meteorológica usada para calcular o risco.",
        )
        st.write(result.risk.reason)
        st.caption(
            f"Fonte: {result.source_label} · {result.source_status} · "
            f"consulta em {result.analyzed_at.strftime('%d/%m/%Y %H:%M:%S')}"
        )

        if result.risk.evidence:
            with st.expander("Por que este risco foi classificado assim?", expanded=True):
                st.caption("Valores observados comparados às regras configuradas para cada cobertura.")
                st.dataframe(
                    [
                        {
                            "Cobertura": item.coverage.title(),
                            "Indicador": item.metric,
                            "Valor previsto": f"{item.observed_value} {item.unit}".strip(),
                            "Comparação": item.operator,
                            "Limite da regra": f"{item.threshold} {item.unit}".strip(),
                            "Resultado": item.resulting_level.name.title(),
                        }
                        for item in result.risk.evidence
                    ],
                    width="stretch",
                    hide_index=True,
                )

        with st.expander("Fluxo dos agentes", expanded=True):
            for index, step in enumerate(result.steps, start=1):
                st.markdown(f"**{index}. {step.agent}**  \n{step.summary}")

        if result.events:
            with st.expander(f"Eventos identificados ({len(result.events)})"):
                for event in result.events:
                    st.write(f"**{event.name.title()}** · {event.date.strftime('%d/%m/%Y')} · {event.detail}")

        if result.communications:
            sms_tab, whatsapp_tab, email_tab = st.tabs(["SMS", "WhatsApp", "E-mail"])
            with sms_tab:
                st.info(result.communications.sms)
                st.caption(f"{len(result.communications.sms)}/160 caracteres")
            with whatsapp_tab:
                st.info(result.communications.whatsapp)
            with email_tab:
                st.markdown(f"**Assunto:** {result.communications.email_subject}")
                st.info(result.communications.email_body)
            st.caption(f"Texto: {result.message_source}. Envio simulado. Nenhuma mensagem foi enviada.")
            if result.communication_review:
                review_label = "Mensagem aprovada pelas verificações" if result.communication_review.approved else "Mensagem requer revisão"
                with st.expander(review_label, expanded=not result.communication_review.approved):
                    for check, passed in result.communication_review.checks.items():
                        st.write(f"{'✅' if passed else '❌'} {check}")
            st.markdown("#### Simular envio")
            st.caption("Escolha os canais. A operação será registrada, mas nenhum provedor externo será chamado.")
            channels = st.multiselect(
                "Canais",
                CHANNELS,
                default=CHANNELS,
                key=f"notification_channels_{result.customer.id}",
            )
            simulate_failure = st.checkbox(
                "Demonstrar falha controlada no primeiro canal",
                key=f"simulate_failure_{result.customer.id}",
                help="Recurso didático: produz uma falha previsível sem chamar provedores externos.",
            )
            if st.button(
                "Simular envio",
                key=f"simulate_delivery_{result.customer.id}",
                disabled=not channels,
            ):
                fail_channels = {channels[0]} if simulate_failure and channels else set()
                attempts = simulate_notification_delivery(result.customer, channels, fail_channels=fail_channels)
                history = st.session_state.setdefault("notification_history", [])
                history.extend(attempt.model_dump() for attempt in attempts)
                st.success(
                    f"Operação {attempts[0].operation_id} concluída em modo simulado. "
                    "Nenhuma mensagem real foi enviada."
                )


st.title("Clima Seguro")
st.markdown(
    '<p class="subtitle">Risco climático claro para decisões rápidas e comunicações responsáveis.</p>',
    unsafe_allow_html=True,
)

try:
    customers = load_customers()
except (OSError, json.JSONDecodeError, ValidationError) as error:
    st.error(f"Não foi possível carregar a base de clientes: {error}")
    st.stop()

with st.container(key="analysis_panel"):
    st.subheader("Nova análise")
    st.caption("Configure a origem dos dados e selecione os segurados que deseja avaliar.")

    source_label = st.segmented_control(
        "Modo da análise",
        ["Previsão atual", "Simulação"],
        default="Previsão atual",
        key="source_picker",
        width="stretch",
    )
    source = DataSource.DEMO if source_label == "Simulação" else DataSource.LIVE
    horizon_days = st.select_slider(
        "Período da previsão",
        options=SUPPORTED_HORIZONS,
        value=DEFAULT_HORIZON_DAYS,
        format_func=lambda days: f"{days} dias",
        key="horizon_picker",
        help=(
            "Define quantos dias futuros serão avaliados. "
            "Períodos maiores ajudam no planejamento, mas possuem maior incerteza meteorológica."
        ),
    )
    if horizon_days >= 5:
        st.caption("Previsões mais distantes possuem maior incerteza.")
    scenario = None
    if source == DataSource.DEMO:
        scenario = st.selectbox(
            "Cenário climático",
            list(SCENARIOS),
            key="scenario_picker",
        )
        st.markdown(
            '<div class="demo-notice"><strong>Dados simulados.</strong> '
            f"{escape(SCENARIOS[scenario]['description'])} "
            "O impacto varia conforme a cobertura do segurado.</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Filtrar clientes", expanded=False):
        filter_city, filter_coverage = st.columns(2)
        cities = sorted({customer.cidade for customer in customers})
        coverages = sorted({customer.tipo_seguro for customer in customers})
        with filter_city:
            selected_cities = st.multiselect("Localidade", cities, placeholder="Todas as localidades")
        with filter_coverage:
            selected_coverages = st.multiselect("Cobertura", coverages, placeholder="Todas as coberturas")

    filtered_customers = [
        customer
        for customer in customers
        if (not selected_cities or customer.cidade in selected_cities)
        and (not selected_coverages or customer.tipo_seguro in selected_coverages)
    ]
    names = [customer.nome for customer in filtered_customers]
    select_all = st.checkbox("Selecionar todos os clientes filtrados", value=True, key="select_all_customers")
    selected_names = st.multiselect(
        "Clientes alvo",
        names,
        default=names if select_all else [],
        placeholder="Pesquise e selecione os clientes",
        disabled=select_all,
        key="customer_picker",
    )
    st.caption(
        f"{len(selected_names)} de {len(names)} clientes selecionados · "
        f"previsão de {horizon_days} dias · envio simulado."
    )
    analyze = st.button("Analisar riscos", type="primary", width="stretch", disabled=not selected_names)

if analyze:
    selected = [customer for customer in customers if customer.nome in selected_names]
    results: list[PipelineResult] = []
    errors: list[tuple[str, str]] = []
    progress = st.progress(0, text="Preparando a análise")

    for index, customer in enumerate(selected, start=1):
        progress.progress((index - 1) / len(selected), text=f"Analisando {customer.nome}")
        try:
            results.append(
                run_insurance_pipeline(
                    customer,
                    source=source,
                    scenario=scenario,
                    horizon_days=horizon_days,
                )
            )
        except WeatherServiceError as error:
            errors.append((customer.nome, str(error)))
        except Exception as error:
            errors.append((customer.nome, f"Erro inesperado: {error}"))

    progress.progress(1.0, text="Análise concluída")
    progress.empty()
    st.session_state.analysis_results = results
    st.session_state.analysis_errors = errors
    st.session_state.analysis_source = source_label
    st.session_state.analysis_horizon = horizon_days

results = st.session_state.get("analysis_results", [])
errors = st.session_state.get("analysis_errors", [])
if results or errors:
    st.subheader("Resultado da análise")
    st.caption(
        f"Origem: {st.session_state.get('analysis_source', 'Não informada')} · "
        f"período analisado: {st.session_state.get('analysis_horizon', DEFAULT_HORIZON_DAYS)} dias · "
        "notificações não enviadas"
    )
    st.markdown(
        '<div class="flow-strip"><span>1 · Obtenção dos dados</span><b>→</b>'
        '<span>2 · Detecção de eventos</span><b>→</b><span>3 · Avaliação do risco</span><b>→</b>'
        '<span>4 · Geração da comunicação</span><b>→</b><span>5 · Envio simulado</span></div>',
        unsafe_allow_html=True,
    )
    high_risks = sum(result.risk.level == RiskLevel.ALTO for result in results)
    medium_risks = sum(result.risk.level == RiskLevel.MEDIO for result in results)
    low_risks = sum(result.risk.level == RiskLevel.BAIXO for result in results)
    analyzed, high_count, medium_count, low_count, error_count = st.columns(5)
    analyzed.metric("Analisados", len(results))
    high_count.metric("Risco alto", high_risks)
    medium_count.metric("Risco médio", medium_risks)
    low_count.metric("Risco baixo", low_risks)
    error_count.metric("Erros", len(errors))

    for result in sorted(results, key=lambda item: item.risk.level, reverse=True):
        show_result(result)
    for customer_name, message in errors:
        st.error(f"{customer_name}: {message}")

    history = st.session_state.get("notification_history", [])
    if history:
        with st.expander(f"Histórico de envios simulados ({len(history)})", expanded=True):
            st.warning("Ambiente de demonstração: nenhuma mensagem real foi enviada.")
            delivered = sum(item["status"] == "Entregue (simulado)" for item in history)
            failed = len(history) - delivered
            delivered_column, failed_column = st.columns(2)
            delivered_column.metric("Entregues (simulado)", delivered)
            failed_column.metric("Falhas (simuladas)", failed)
            st.dataframe(
                [
                    {
                        "Operação": item["operation_id"],
                        "Data e hora": item["created_at"].strftime("%d/%m/%Y %H:%M:%S"),
                        "Cliente": item["customer_name"],
                        "Canal": item["channel"],
                        "Destinatário": item["recipient"],
                        "Status": item["status"],
                        "Motivo da falha": item.get("failure_reason") or "—",
                    }
                    for item in reversed(history)
                ],
                width="stretch",
                hide_index=True,
            )
            st.download_button(
                "Exportar histórico em CSV",
                data=notification_history_csv(history),
                file_name="historico-envios-simulados.csv",
                mime="text/csv",
            )
else:
    st.markdown(
        '<section class="empty-state"><div class="empty-icon">⌁</div>'
        '<h3>Nenhuma análise executada</h3>'
        '<p>Selecione os clientes e inicie uma análise para consultar os riscos climáticos.</p></section>',
        unsafe_allow_html=True,
    )

with st.expander(f"Clientes monitorados ({len(customers)})", expanded=False):
    st.caption("Carteira incluída no monitoramento preventivo.")
    st.markdown(customer_table(customers), unsafe_allow_html=True)
