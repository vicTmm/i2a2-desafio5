from __future__ import annotations

import json
from datetime import datetime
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
    RiskAssessment,
    RiskLevel,
    WeatherForecast,
    mask_email,
    mask_phone,
)
from notifications import CHANNELS, simulate_notification_delivery
from risk_engine import RULES, _coverages
from tools.scenario_tool import SCENARIOS
from tools.weather_tool import WeatherServiceError
from ui_theme import theme_css


load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
SESSION_SCHEMA_VERSION = 3

st.set_page_config(
    page_title="Clima Seguro",
    page_icon="●",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(theme_css(), unsafe_allow_html=True)

if st.session_state.get("schema_version") != SESSION_SCHEMA_VERSION:
    for stale_key in (
        "analysis_results",
        "analysis_errors",
        "analysis_source",
        "analysis_horizon",
        "notification_history",
        "insured_result",
        "insured_customer_id",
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
        f"<td><strong>{escape(customer.nome)}</strong></td>"
        f"<td>{escape(customer.cidade)}</td>"
        f"<td><span class=\"telemetry-pill pill-sim\">{escape(customer.tipo_seguro)}</span></td>"
        f"<td><code>{escape(mask_phone(customer.telefone))}</code></td>"
        f"<td><code>{escape(mask_email(getattr(customer, 'email', None)))}</code></td>"
        "</tr>"
        for customer in customers
    )
    return (
        '<div class="customer-table-wrap"><table class="customer-table">'
        "<thead><tr><th>Cliente</th><th>Localidade</th><th>Tipo de Seguro</th><th>Telefone</th><th>E-mail</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )


def render_decision_matrix(customer: Customer, forecast: WeatherForecast, risk: RiskAssessment) -> str:
    """Render an auditable rule verification table showing predicted value, operator, threshold, and coverage."""
    coverages = _coverages(customer.tipo_seguro)
    if not coverages:
        return (
            '<div class="audit-table-wrap"><table class="audit-table">'
            '<thead><tr><th>Variável</th><th>Valor Previsto</th><th>Operador</th><th>Limiar</th><th>Cobertura</th><th>Resultado</th></tr></thead>'
            f'<tbody><tr><td colspan="6">Nenhuma regra cadastrada para o seguro <em>{escape(customer.tipo_seguro)}</em>.</td></tr></tbody>'
            '</table></div>'
        )

    max_rain = max(day.precipitation_mm for day in forecast.days)
    max_wind = max(day.max_wind_kmh for day in forecast.days)
    codes = {day.weather_code for day in forecast.days}

    rows = []
    for coverage in coverages:
        rule = RULES[coverage]
        cov_name = coverage.capitalize()

        # Chuva check
        if max_rain >= rule.high_rain:
            rain_tag = '<span class="audit-tag audit-tag-trigger">Gatilho ALTO Ativado</span>'
            rain_op = "≥"
            rain_threshold = f"{rule.high_rain:.1f} mm (Alto)"
        elif max_rain >= rule.medium_rain:
            rain_tag = '<span class="audit-tag audit-tag-trigger">Gatilho MÉDIO Ativado</span>'
            rain_op = "≥"
            rain_threshold = f"{rule.medium_rain:.1f} mm (Médio)"
        else:
            rain_tag = '<span class="audit-tag audit-tag-pass">Conforme (Sem Risco)</span>'
            rain_op = "<"
            rain_threshold = f"{rule.medium_rain:.1f} mm (Médio)"

        rows.append(
            f"<tr><td><strong>Precipitação Máxima</strong></td>"
            f"<td><code>{max_rain:.1f} mm</code></td>"
            f"<td style='text-align:center; font-weight:700;'>{rain_op}</td>"
            f"<td><code>{rain_threshold}</code></td>"
            f"<td>{cov_name}</td>"
            f"<td>{rain_tag}</td></tr>"
        )

        # Vento check
        if max_wind >= rule.high_wind:
            wind_tag = '<span class="audit-tag audit-tag-trigger">Gatilho ALTO Ativado</span>'
            wind_op = "≥"
            wind_threshold = f"{rule.high_wind:.1f} km/h (Alto)"
        elif max_wind >= rule.medium_wind:
            wind_tag = '<span class="audit-tag audit-tag-trigger">Gatilho MÉDIO Ativado</span>'
            wind_op = "≥"
            wind_threshold = f"{rule.medium_wind:.1f} km/h (Médio)"
        else:
            wind_tag = '<span class="audit-tag audit-tag-pass">Conforme (Sem Risco)</span>'
            wind_op = "<"
            wind_threshold = f"{rule.medium_wind:.1f} km/h (Médio)"

        rows.append(
            f"<tr><td><strong>Velocidade Máxima do Vento</strong></td>"
            f"<td><code>{max_wind:.1f} km/h</code></td>"
            f"<td style='text-align:center; font-weight:700;'>{wind_op}</td>"
            f"<td><code>{wind_threshold}</code></td>"
            f"<td>{cov_name}</td>"
            f"<td>{wind_tag}</td></tr>"
        )

        # Fenômenos severos (Granizo / Tempestade)
        hail_codes = {96, 99}
        storm_codes = {95, 96, 99}
        if coverage == "automovel" and (codes & hail_codes):
            active_codes = ", ".join(str(c) for c in sorted(codes & hail_codes))
            hail_tag = '<span class="audit-tag audit-tag-trigger">Gatilho ALTO Ativado</span>'
            rows.append(
                f"<tr><td><strong>Granizo</strong></td>"
                f"<td><code>Código {active_codes}</code></td>"
                f"<td style='text-align:center; font-weight:700;'>in</td>"
                f"<td><code>[96, 99]</code></td>"
                f"<td>{cov_name}</td>"
                f"<td>{hail_tag}</td></tr>"
            )
        elif codes & storm_codes:
            active_codes = ", ".join(str(c) for c in sorted(codes & storm_codes))
            storm_tag = '<span class="audit-tag audit-tag-trigger">Gatilho MÉDIO Ativado</span>'
            rows.append(
                f"<tr><td><strong>Tempestade</strong></td>"
                f"<td><code>Código {active_codes}</code></td>"
                f"<td style='text-align:center; font-weight:700;'>in</td>"
                f"<td><code>[95, 96, 99]</code></td>"
                f"<td>{cov_name}</td>"
                f"<td>{storm_tag}</td></tr>"
            )

    table_rows = "".join(rows)
    return (
        '<div class="audit-table-wrap"><table class="audit-table">'
        "<thead><tr><th>Variável Meteorológica</th><th>Valor Previsto</th><th>Operador</th><th>Limiar da Regra</th><th>Cobertura</th><th>Status da Avaliação</th></tr></thead>"
        f"<tbody>{table_rows}</tbody></table></div>"
    )


def show_operation_result(result: PipelineResult) -> None:
    """Render a comprehensive, auditable card for an analyzed customer in the Operation view."""
    level_badges = {
        RiskLevel.BAIXO: '<span class="risk-badge risk-badge-low">Risco Baixo</span>',
        RiskLevel.MEDIO: '<span class="risk-badge risk-badge-medium">Risco Médio</span>',
        RiskLevel.ALTO: '<span class="risk-badge risk-badge-high">Risco Alto</span>',
    }
    badge_html = level_badges[result.risk.level]
    max_rain = max(day.precipitation_mm for day in result.forecast.days)
    max_wind = max(day.max_wind_kmh for day in result.forecast.days)

    with st.container(border=True):
        col_info, col_risk = st.columns([3, 2])
        with col_info:
            st.markdown(f"### {result.customer.nome}")
            st.caption(
                f"Localidade: **{result.customer.cidade}** · "
                f"Cobertura: **{result.customer.tipo_seguro}** · "
                f"Telefone: `{mask_phone(result.customer.telefone)}`"
            )
        with col_risk:
            st.markdown(
                f"<div style='text-align: right; padding-top: 0.25rem;'>{badge_html}</div>",
                unsafe_allow_html=True,
            )
            if result.risk.notify:
                st.markdown(
                    "<div style='text-align: right; color: #B45309; font-size: 0.8rem; font-weight: 600; margin-top: 0.35rem;'>Comunicação Preventiva Recomendada</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<div style='text-align: right; color: #15803D; font-size: 0.8rem; font-weight: 600; margin-top: 0.35rem;'>Dentro dos limites normais</div>",
                    unsafe_allow_html=True,
                )

        st.markdown("---")

        # Telemetry metrics
        m_rain, m_wind, m_days, m_status = st.columns(4)
        m_rain.metric("Chuva máxima", f"{max_rain:.1f} mm")
        m_wind.metric("Vento máximo", f"{max_wind:.1f} km/h")
        m_days.metric("Janela avaliada", f"{len(result.forecast.days)} dias")
        m_status.metric(
            "Decisão da regra",
            "Notificar" if result.risk.notify else "Monitorar",
            help="Definido pelo motor de regras determinístico risk_engine.py.",
        )

        st.info(f"Parecer Técnico: {result.risk.reason}")

        # Events breakdown
        if result.events:
            events_html = "".join(
                f"<span class='telemetry-pill pill-demo' style='margin-right: 0.4rem; margin-bottom: 0.4rem;'>"
                f"{event.name.title()} ({event.date.strftime('%d/%m')}): {event.detail}</span>"
                for event in result.events
            )
            st.markdown(f"**Eventos Meteorológicos Detectados ({len(result.events)}):**", unsafe_allow_html=True)
            st.markdown(f"<div style='margin: 0.4rem 0 0.8rem;'>{events_html}</div>", unsafe_allow_html=True)

        # Auditable Decision Matrix
        with st.expander("Explicação Auditável da Decisão (Matriz de Limiares)", expanded=False):
            st.caption("Verificação determinística de limiares configurados para as coberturas da apólice:")
            st.markdown(render_decision_matrix(result.customer, result.forecast, result.risk), unsafe_allow_html=True)

        # Agent execution timeline
        with st.expander("Rastreabilidade da Execução dos Agentes", expanded=False):
            for index, step in enumerate(result.steps, start=1):
                st.markdown(f"**{index}. {step.agent}** (`{step.status}`): {step.summary}")

        # Communications preview & simulation
        if result.communications:
            st.markdown("#### Comunicações Preventivas Geradas")
            st.caption(
                f"Redação: **{result.message_source}** · Envio em modo simulado (nenhum provedor externo é acionado)."
            )

            sms_tab, wa_tab, email_tab = st.tabs(["SMS (160 caracteres)", "WhatsApp", "E-mail"])
            with sms_tab:
                st.markdown(f"<div class='channel-box'>{escape(result.communications.sms)}</div>", unsafe_allow_html=True)
                sms_len = len(result.communications.sms)
                sms_color = "#15803D" if sms_len <= 160 else "#B91C1C"
                st.markdown(
                    f"<small style='color: {sms_color}; font-weight: 600;'>Comprimento: {sms_len}/160 caracteres</small>",
                    unsafe_allow_html=True,
                )
            with wa_tab:
                st.markdown(f"<div class='channel-box'>{escape(result.communications.whatsapp)}</div>", unsafe_allow_html=True)
            with email_tab:
                st.markdown(f"**Assunto:** `{result.communications.email_subject}`")
                st.markdown(f"<div class='channel-box'>{escape(result.communications.email_body)}</div>", unsafe_allow_html=True)

            st.markdown("##### Simulação de Despacho Operacional")
            col_channels, col_button = st.columns([3, 2])
            with col_channels:
                channels = st.multiselect(
                    "Canais de envio",
                    CHANNELS,
                    default=list(CHANNELS),
                    key=f"notification_channels_{result.customer.id}",
                )
            with col_button:
                st.write("")
                st.write("")
                if st.button(
                    f"Simular Envio ({result.customer.nome.split()[0]})",
                    key=f"simulate_delivery_{result.customer.id}",
                    disabled=not channels,
                    use_container_width=True,
                ):
                    attempts = simulate_notification_delivery(result.customer, channels)
                    history = st.session_state.setdefault("notification_history", [])
                    history.extend(attempt.model_dump() for attempt in attempts)
                    st.success(
                        f"Operação {attempts[0].operation_id} registrada com sucesso em modo simulado. "
                        "Nenhuma mensagem real foi enviada."
                    )


def render_policyholder_view(customers: list[Customer]) -> None:
    """Render the Policyholder (Segurado) Portal view with clean, balanced customer-centric experience."""
    st.markdown("## Portal do Segurado")
    st.markdown(
        '<p class="subtitle">Acompanhe as condições meteorológicas em sua região, orientações de proteção para o seu bem segurado e coberturas ativas.</p>',
        unsafe_allow_html=True,
    )

    with st.container(key="insured_panel"):
        col_select, col_btn = st.columns([3, 1])
        with col_select:
            customer_names = [customer.nome for customer in customers]
            selected_name = st.selectbox(
                "Selecione o Segurado",
                customer_names,
                key="insured_customer",
            )
        with col_btn:
            st.write("")
            st.write("")
            st.button("Consultar Previsão & Proteção", key="insured_analyze", use_container_width=True)

    selected_customer = next(c for c in customers if c.nome == selected_name)

    # Search for an existing result in session state or run a quick live assessment
    existing_results = {r.customer.id: r for r in st.session_state.get("analysis_results", [])}
    if selected_customer.id in existing_results:
        result = existing_results[selected_customer.id]
    else:
        with st.spinner(f"Consultando dados meteorológicos para {selected_customer.cidade}..."):
            result = run_insurance_pipeline(
                selected_customer,
                source=DataSource.LIVE,
                horizon_days=DEFAULT_HORIZON_DAYS,
            )

    # Hero card styling based on risk level
    level_classes = {
        RiskLevel.BAIXO: ("policyholder-hero-low", "Condições Climatológicas Estáveis", "Tudo Seguro", "#15803D"),
        RiskLevel.MEDIO: ("policyholder-hero-medium", "Atenção Preventiva Recomendada", "Risco Moderado", "#B45309"),
        RiskLevel.ALTO: ("policyholder-hero-high", "Alerta Meteorológico Crítico", "Risco Elevado", "#B91C1C"),
    }
    hero_cls, hero_title, hero_status, hero_color = level_classes[result.risk.level]
    max_rain = max(day.precipitation_mm for day in result.forecast.days)
    max_wind = max(day.max_wind_kmh for day in result.forecast.days)

    st.markdown(
        f"""
        <div class="policyholder-hero {hero_cls}">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 1rem;">
                <div>
                    <span style="font-size: 0.75rem; font-weight: 700; color: {hero_color}; text-transform: uppercase; letter-spacing: 0.05em;">{hero_status}</span>
                    <h2 style="margin: 0.2rem 0 0.5rem; color: #09090B;">{hero_title}</h2>
                    <p style="margin: 0; color: #52525B; font-size: 0.92rem; line-height: 1.5;">
                        Olá, <strong>{escape(result.customer.nome)}</strong>. Monitoramento ativo para <strong>{escape(result.customer.cidade)}</strong> · Apólice de Seguro <strong>{escape(result.customer.tipo_seguro)}</strong>.
                    </p>
                </div>
                <div style="background: #FAFAFA; border: 1px solid #E4E4E7; border-radius: 6px; padding: 0.5rem 0.85rem; text-align: right;">
                    <span style="font-size: 0.7rem; color: #71717A; text-transform: uppercase; font-weight: 600;">Janela de Previsão</span><br>
                    <strong style="color: #09090B; font-size: 0.92rem;">Próximos {len(result.forecast.days)} dias</strong>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Key weather indicators
    col_w1, col_w2, col_w3 = st.columns(3)
    col_w1.metric("Precipitação Máxima Prevista", f"{max_rain:.1f} mm", help="Volume máximo estimado para o período.")
    col_w2.metric("Velocidade Máxima do Vento", f"{max_wind:.1f} km/h", help="Rajadas máximas esperadas.")
    col_w3.metric(
        "Fonte Meteorológica",
        result.source_label,
        help="Provedor meteorológico integrado.",
    )

    # Contextual Risk Scenario & Asset-Specific Guidance (Full-width clean card)
    st.markdown("### Avaliação de Risco & Impacto no Bem Segurado")
    with st.container(border=True):
        st.markdown("#### Cenário na sua Região")
        st.write(result.risk.reason)

        insurance_lower = result.customer.tipo_seguro.lower()
        if "automóvel" in insurance_lower:
            st.markdown(
                """
                <div class="action-card" style="margin-top: 0.75rem; margin-bottom: 0;">
                    <div class="action-card-header">
                        <span class="action-card-tag">Automóvel</span>
                        <span>Recomendação para o Veículo</span>
                    </div>
                    <p style="margin: 0; font-size: 0.85rem; color: #52525B; line-height: 1.45;">
                        Possibilidade de granizo ou alagamento em vias públicas. Mantenha o veículo em local coberto, evite estacionar sob árvores e não trafegue por vias com histórico de alagamento durante os períodos de instabilidade.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif "residencial" in insurance_lower:
            st.markdown(
                """
                <div class="action-card" style="margin-top: 0.75rem; margin-bottom: 0;">
                    <div class="action-card-header">
                        <span class="action-card-tag">Residencial</span>
                        <span>Recomendação para o Imóvel</span>
                    </div>
                    <p style="margin: 0; font-size: 0.85rem; color: #52525B; line-height: 1.45;">
                        Ventos fortes e chuvas intensas podem causar sobrecarga de calhas e destelhamento. Recolha objetos soltos em áreas externas, verifique a fixação de telhas e certifique-se de que ralos estejam desobstruídos.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif "empresarial" in insurance_lower:
            st.markdown(
                """
                <div class="action-card" style="margin-top: 0.75rem; margin-bottom: 0;">
                    <div class="action-card-header">
                        <span class="action-card-tag">Empresarial</span>
                        <span>Recomendação para a Operação</span>
                    </div>
                    <p style="margin: 0; font-size: 0.85rem; color: #52525B; line-height: 1.45;">
                        Verifique calhas industriais, eleve estoques e equipamentos elétricos sensíveis do solo e instrua a equipe operacional sobre os procedimentos de segurança patrimonial durante o período previsto.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Active Policy Coverage Details & Emergency Help
    st.markdown("### Cobertura da Apólice & Assistência 24h")
    with st.container(border=True):
        col_cov1, col_cov2, col_cov3 = st.columns(3)
        col_cov1.markdown(f"**Segurado:** {result.customer.nome}")
        col_cov1.markdown(f"**Localidade Coberta:** {result.customer.cidade}")
        col_cov2.markdown(f"**Tipo de Seguro:** {result.customer.tipo_seguro}")
        col_cov2.markdown(f"**Telefone Cadastrado:** `{mask_phone(result.customer.telefone)}`")
        col_cov3.markdown(f"**Status da Apólice:** Ativa")
        col_cov3.markdown(f"**Assistência Meteorológica:** Inclusa")

    # Customer Friendly Notification Feed (Inbox)
    if result.communications and result.risk.notify:
        with st.expander("Último Comunicado de Alerta Emitido", expanded=False):
            st.markdown(f"**Mensagem recebida:**")
            st.info(result.communications.whatsapp)
            st.caption("Você recebe esses alertas preventivos automaticamente via SMS e WhatsApp.")


# ---------------------------------------------------------
# HEADER & GLOBAL NAVIGATION
# ---------------------------------------------------------

col_brand, col_nav = st.columns([2, 1])
with col_brand:
    st.title("Clima Seguro")
    st.markdown(
        '<p class="subtitle">Comunicação preventiva e gestão de riscos meteorológicos para seguradoras.</p>',
        unsafe_allow_html=True,
    )

with col_nav:
    view_selection = st.segmented_control(
        "Navegação do Sistema",
        ["Operação", "Visão do segurado"],
        default="Operação",
        key="experience_picker",
        width="stretch",
    )

# Load database of customers
try:
    customers = load_customers()
except (OSError, json.JSONDecodeError, ValidationError) as error:
    st.error(f"Não foi possível carregar a base de clientes: {error}")
    st.stop()


# ---------------------------------------------------------
# VIEW 1: OPERAÇÃO (ADMINISTRADOR)
# ---------------------------------------------------------
if view_selection != "Visão do segurado":
    # Telemetry and state bar
    st.markdown(
        f"""
        <div class="telemetry-bar">
            <div class="telemetry-item">
                <strong>Origem Meteorológica:</strong>
                <span class="telemetry-pill pill-live">Open-Meteo API v1</span>
            </div>
            <div class="telemetry-item">
                <strong>Base de Segurados:</strong>
                <span class="telemetry-pill pill-sim">{len(customers)} clientes monitorados</span>
            </div>
            <div class="telemetry-item">
                <strong>Ambiente:</strong>
                <span class="telemetry-pill pill-demo">Demonstração / Disparo Simulado</span>
            </div>
            <div class="telemetry-item" style="margin-left: auto;">
                <small>Última checagem: {datetime.now().strftime('%d/%m/%Y %H:%M')}</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="analysis_panel"):
        st.subheader("Configuração da Análise de Risco")
        st.caption("Defina os parâmetros meteorológicos, horizontes e selecione a carteira de segurados a avaliar.")

        col_mode, col_horizon = st.columns([1, 1])
        with col_mode:
            source_label = st.segmented_control(
                "Modo da análise",
                ["Previsão atual", "Simulação"],
                default="Previsão atual",
                key="source_picker",
                width="stretch",
            )
            source = DataSource.DEMO if source_label == "Simulação" else DataSource.LIVE

        with col_horizon:
            horizon_days = st.select_slider(
                "Período da previsão (horizonte)",
                options=SUPPORTED_HORIZONS,
                value=DEFAULT_HORIZON_DAYS,
                format_func=lambda days: f"{days} dias",
                key="horizon_picker",
                help="Define a quantidade de dias futuros avaliados para calcular o risco.",
            )

        if horizon_days >= 5:
            st.caption("Aviso: Previsões de 5 ou 7 dias possuem maior incerteza meteorológica inerente.")

        scenario = None
        if source == DataSource.DEMO:
            scenario = st.selectbox(
                "Cenário climático controlado",
                list(SCENARIOS),
                key="scenario_picker",
            )
            st.markdown(
                '<div class="demo-notice"><strong>Dados simulados.</strong> '
                f"{escape(SCENARIOS[scenario]['description'])} "
                "O impacto e a severidade variam conforme as coberturas de cada apólice.</div>",
                unsafe_allow_html=True,
            )

        with st.expander("Filtrar carteira de clientes", expanded=False):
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

        col_chk, col_summary = st.columns([1, 1])
        with col_chk:
            select_all = st.checkbox("Selecionar todos os clientes filtrados", value=True, key="select_all_customers")
        with col_summary:
            st.caption(f"Carteira disponível no filtro: **{len(filtered_customers)} clientes**")

        selected_names = st.multiselect(
            "Segurados selecionados para avaliação",
            names,
            default=names if select_all else [],
            placeholder="Selecione um ou mais clientes",
            disabled=select_all,
            key="customer_picker",
        )

        st.caption(
            f"**{len(selected_names)} de {len(names)} segurados selecionados** · "
            f"Horizonte de {horizon_days} dias · Origem: {source_label}."
        )
        analyze = st.button(
            "Analisar riscos",
            type="primary",
            use_container_width=True,
            disabled=not selected_names,
        )

    if analyze:
        selected = [customer for customer in customers if customer.nome in selected_names]
        results: list[PipelineResult] = []
        errors: list[tuple[str, str]] = []
        progress = st.progress(0, text="Iniciando orquestração dos agentes...")

        for index, customer in enumerate(selected, start=1):
            progress.progress((index - 1) / len(selected), text=f"Analisando {customer.nome} ({customer.cidade})...")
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

        progress.progress(1.0, text="Análise concluída com sucesso!")
        progress.empty()
        st.session_state.analysis_results = results
        st.session_state.analysis_errors = errors
        st.session_state.analysis_source = source_label
        st.session_state.analysis_horizon = horizon_days

    # ---------------------------------------------------------
    # OPERATIONAL RESULTS DISPLAY
    # ---------------------------------------------------------
    results = st.session_state.get("analysis_results", [])
    errors = st.session_state.get("analysis_errors", [])

    if results or errors:
        st.markdown("## Painel de Monitoramento & Resultados")
        st.caption(
            f"Origem dos dados: **{st.session_state.get('analysis_source', 'Não informada')}** · "
            f"Horizonte: **{st.session_state.get('analysis_horizon', DEFAULT_HORIZON_DAYS)} dias** · "
            f"Executado em: **{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}**"
        )

        st.markdown(
            '<div class="flow-strip"><span>1 · Coleta Meteorológica</span><b>→</b>'
            '<span>2 · Detecção de Eventos</span><b>→</b><span>3 · Matriz de Regras</span><b>→</b>'
            '<span>4 · Geração de Mensagens</span><b>→</b><span>5 · Despacho Simulado</span></div>',
            unsafe_allow_html=True,
        )

        # Metrics KPI cards
        high_risks = sum(result.risk.level == RiskLevel.ALTO for result in results)
        medium_risks = sum(result.risk.level == RiskLevel.MEDIO for result in results)
        low_risks = sum(result.risk.level == RiskLevel.BAIXO for result in results)
        notify_count = sum(result.risk.notify for result in results)

        kpi_total, kpi_high, kpi_medium, kpi_low, kpi_notify, kpi_err = st.columns(6)
        kpi_total.metric("Total Analisados", len(results))
        kpi_high.metric("Risco Alto", high_risks)
        kpi_medium.metric("Risco Médio", medium_risks)
        kpi_low.metric("Risco Baixo", low_risks)
        kpi_notify.metric("Notificações Sugeridas", notify_count)
        kpi_err.metric("Falhas / Erros", len(errors))

        # Batch simulation action
        if notify_count > 0:
            with st.container(border=True):
                col_batch_info, col_batch_btn = st.columns([3, 1])
                with col_batch_info:
                    st.markdown(
                        f"**Simulação Global em Lote:** Há **{notify_count} segurado(s)** elegíveis para comunicação preventiva."
                    )
                    st.caption("Dispara a simulação para todos os segurados com recomendação ativa em todos os canais.")
                with col_batch_btn:
                    if st.button("Simular Envio em Lote", use_container_width=True):
                        history = st.session_state.setdefault("notification_history", [])
                        total_simulated = 0
                        for res in results:
                            if res.risk.notify:
                                attempts = simulate_notification_delivery(res.customer, list(CHANNELS))
                                history.extend(attempt.model_dump() for attempt in attempts)
                                total_simulated += len(attempts)
                        st.success(f"Simulação concluída! {total_simulated} notificações simuladas geradas no histórico.")

        # Show each individual customer result
        st.markdown("### Detalhamento por Segurado")
        for result in sorted(results, key=lambda item: item.risk.level, reverse=True):
            show_operation_result(result)

        for customer_name, message in errors:
            st.error(f"Erro ({customer_name}): {message}")

        # Simulated Notification History
        history = st.session_state.get("notification_history", [])
        if history:
            with st.expander(f"Histórico Auditável de Envios Simulados ({len(history)} registros)", expanded=True):
                st.warning("Ambiente de demonstração: todas as operações abaixo são registros simulados para auditoria.")
                st.dataframe(
                    [
                        {
                            "Operação": item["operation_id"],
                            "Data e Hora": item["created_at"].strftime("%d/%m/%Y %H:%M:%S"),
                            "Segurado": item["customer_name"],
                            "Canal": item["channel"],
                            "Destinatário Mascarado": item["recipient"],
                            "Status de Envio": item["status"],
                        }
                        for item in reversed(history)
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
    else:
        st.markdown(
            '<section class="empty-state"><div class="empty-icon">●</div>'
            '<h3>Nenhuma análise executada no momento</h3>'
            '<p>Selecione a origem dos dados, o horizonte de previsão e os segurados desejados no painel acima para calcular os riscos meteorológicos.</p></section>',
            unsafe_allow_html=True,
        )

    # Monitor portfolio
    with st.expander(f"Carteira Completa de Clientes Monitorados ({len(customers)})", expanded=False):
        st.caption("Lista de segurados cadastrados na base de monitoramento preventivo.")
        st.markdown(customer_table(customers), unsafe_allow_html=True)


# ---------------------------------------------------------
# VIEW 2: VISÃO DO SEGURADO
# ---------------------------------------------------------
else:
    render_policyholder_view(customers)
