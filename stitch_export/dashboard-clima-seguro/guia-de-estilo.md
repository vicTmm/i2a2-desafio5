# Guia de Estilo e Especificações - Clima Seguro

## 1. Paleta de Cores

### Tema Claro
- **Fundo Principal:** #F4F6F8 (Sutil, reduz fadiga visual)
- **Superfícies:** #FFFFFF (Cards e painéis)
- **Texto Principal:** #101828 (Alta legibilidade)
- **Texto Secundário:** #475467
- **Bordas:** #D0D5DD
- **Primária:** #155EEF (Azul SaaS profissional)
- **Sucesso:** #079455
- **Atenção:** #DC6803
- **Erro:** #D92D20

### Tema Escuro
- **Fundo Principal:** #0B0F17 (Profundo, moderno)
- **Superfícies:** #151B26
- **Superfícies Secundárias:** #1B2330
- **Texto Principal:** #F2F4F7
- **Texto Secundário:** #B3BBC8
- **Bordas:** #344054
- **Primária:** #84ADFF
- **Sucesso:** #6CE9A6
- **Atenção:** #FEC84B
- **Erro:** #FDA29B

## 2. Tipografia
- **Fonte:** Inter (Sans-serif)
- **Títulos:** Bold, 24px - 32px
- **Subtítulos:** Medium, 16px - 18px
- **Corpo:** Regular, 14px - 16px
- **Labels/Controles:** Medium, 14px (Mínimo recomendado para Streamlit)

## 3. Espaçamento e Medidas
- **Grid:** Múltiplos de 8px (8, 16, 24, 32, 48).
- **Cantos Arredondados:** 12px (padrão para cards e botões).
- **Padding de Containers:** 24px.
- **Largura Máxima (Desktop):** 1200px.

## 4. Componentes Streamlit
- **Sidebar:** `st.sidebar` para navegação e configurações globais.
- **Métricas:** `st.metric` para os cartões de indicadores.
- **Colunas:** `st.columns` para layouts horizontais (ex: 4 cartões de agentes).
- **Abas:** `st.tabs` para os canais de mensagem (SMS, WhatsApp, E-mail).
- **Tabelas:** `st.dataframe` ou `st.table` para listagem de clientes.
- **Status:** `st.status` ou containers customizados para os estados dos agentes.
- **Expanders:** `st.expander` para detalhes de lógica de decisão.

## 5. Acessibilidade
- Contraste WCAG AA garantido em ambos os temas.
- Áreas de clique de botões e seletores com 44px de altura.
- Indicação de risco por Cor + Ícone + Texto (ex: 🔴 Alto).
