def theme_css() -> str:
    """Return the Shadcn UI (Zinc/Neutral) clean design system without emojis."""
    return """
    <style>
    :root { color-scheme: light only; }
    
    /* Base typography & rendering - Shadcn UI Zinc Palette */
    .stApp, [data-testid="stAppViewContainer"] {
        background: #F4F6F8;
        color: #09090B;
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
    }
    
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1400px; padding: 2rem 2.5rem 4rem; }
    
    /* Typography hierarchy */
    h1 {
        color: #09090B !important;
        font-size: 1.85rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.03em !important;
        margin-bottom: 0.25rem !important;
        line-height: 1.25 !important;
    }
    h2 {
        color: #18181B !important;
        font-size: 1.35rem !important;
        font-weight: 650 !important;
        letter-spacing: -0.02em !important;
        margin-bottom: 0.4rem !important;
    }
    h3 {
        color: #27272A !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em !important;
    }
    .subtitle {
        color: #71717A;
        font-size: 0.9rem;
        margin: -0.15rem 0 1.5rem;
        line-height: 1.5;
        font-weight: 450;
    }
    
    /* Telemetry & Status Bar - Shadcn Muted Surface */
    .telemetry-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 1.25rem;
        align-items: center;
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        padding: 0.65rem 1rem;
        margin-bottom: 1.25rem;
        font-size: 0.82rem;
        color: #71717A;
    }
    .telemetry-item { display: flex; align-items: center; gap: 0.45rem; }
    .telemetry-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.75rem;
        letter-spacing: 0.02em;
    }
    .pill-live { background: #F0FDF4; color: #15803D; border: 1px solid #BBF7D0; }
    .pill-demo { background: #F4F4F5; color: #18181B; border: 1px solid #E4E4E7; }
    .pill-sim { background: #F4F4F5; color: #52525B; border: 1px solid #E4E4E7; }
    
    /* Metrics - Shadcn Card Style */
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        min-height: 95px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
    }
    [data-testid="stMetricLabel"] {
        color: #71717A;
        font-weight: 600;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    [data-testid="stMetricValue"] {
        color: #09090B;
        font-weight: 700;
        font-size: 1.5rem;
        letter-spacing: -0.03em;
    }
    
    /* Panels */
    .st-key-analysis_panel, .st-key-customer_panel, .st-key-insured_panel, .st-key-policyholder_panel {
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        margin-top: 1rem;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
    }
    .st-key-customer_panel { margin-top: 1rem; }
    .st-key-analysis_panel h3 { margin-bottom: 0.75rem; }
    
    /* Form & Input Controls - Shadcn Segmented Control with Individual Spacing */
    [data-testid="stButtonGroup"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    [data-testid="stButtonGroup"] > div,
    [data-testid="stButtonGroup"] > div > div {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        gap: 0.55rem !important;
        display: flex !important;
    }
    [data-testid="stButtonGroup"] button {
        background: #FFFFFF !important;
        border: 1px solid #E4E4E7 !important;
        border-radius: 6px !important;
        color: #52525B !important;
        min-height: 38px !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
        flex: 1 1 auto !important;
        margin: 0 !important;
        transition: all 0.15s ease !important;
    }
    [data-testid="stButtonGroup"] button[aria-pressed="true"] {
        background: #18181B !important;
        border-color: #18181B !important;
        color: #FAFAFA !important;
        font-weight: 600 !important;
    }
    [data-testid="stButtonGroup"] button:hover {
        background: #F4F4F5 !important;
        color: #09090B !important;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"],
    [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border: 1px solid #D4D4D8 !important;
        border-radius: 6px !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
        color: #09090B !important;
        font-size: 0.88rem !important;
        overflow: hidden !important;
        transition: border-color 0.12s ease, box-shadow 0.12s ease !important;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"]:hover,
    [data-baseweb="select"] > div:hover {
        border-color: #A1A1AA !important;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"]:focus-within,
    [data-baseweb="select"] > div:focus-within {
        border-color: #155EEF !important;
        box-shadow: 0 0 0 1px #155EEF !important;
    }
    [role="listbox"],
    [data-testid="stSelectboxVirtualDropdown"] {
        background: #FFFFFF !important;
        border: 1px solid #D4D4D8 !important;
        border-radius: 6px !important;
        box-shadow: 0 8px 24px rgba(24, 24, 27, 0.12) !important;
        color: #09090B !important;
        overflow: hidden !important;
    }
    [role="listbox"] [role="option"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] {
        background: #FFFFFF !important;
        color: #09090B !important;
    }
    [role="listbox"] [role="option"]:hover,
    [role="listbox"] [role="option"][aria-selected="true"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] {
        background: #F4F4F5 !important;
        color: #09090B !important;
    }
    
    /* Buttons - Shadcn Primary & Secondary */
    div.stButton > button[kind="primary"] {
        background: #18181B;
        border: 1px solid #18181B;
        border-radius: 6px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        color: #FAFAFA;
        font-weight: 600;
        font-size: 0.875rem;
        min-height: 38px;
        transition: all 0.12s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        background: #27272A;
        border-color: #27272A;
    }
    div.stButton > button[kind="primary"]:focus { box-shadow: 0 0 0 2px rgba(24, 24, 27, 0.2); }
    div.stButton > button[kind="secondary"] {
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 6px;
        color: #27272A;
        font-weight: 550;
        font-size: 0.875rem;
        min-height: 38px;
    }
    div.stButton > button[kind="secondary"]:hover {
        background: #F4F4F5;
        color: #09090B;
    }
    
    /* Notices & Banners */
    .demo-notice {
        background: #F4F4F5;
        border: 1px solid #E4E4E7;
        border-left: 3px solid #71717A;
        border-radius: 6px;
        color: #27272A;
        line-height: 1.45;
        margin: 0.65rem 0;
        padding: 0.75rem 1rem;
        font-size: 0.85rem;
    }
    .sim-disclaimer-banner {
        background: #F4F4F5;
        border: 1px solid #E4E4E7;
        border-radius: 6px;
        padding: 0.5rem 0.85rem;
        font-size: 0.78rem;
        color: #52525B;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    
    [data-testid="stAlert"] {
        background: #F4F4F5 !important;
        border: 1px solid #E4E4E7 !important;
        border-radius: 6px;
    }
    [data-testid="stAlert"] * { color: #18181B !important; }
    
    /* Tables - Shadcn Table */
    .customer-table-wrap, .audit-table-wrap {
        overflow-x: auto;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        background: #FFFFFF;
        margin: 0.65rem 0;
    }
    .customer-table, .audit-table {
        width: 100%;
        border-collapse: collapse;
        background: #FFFFFF;
        color: #09090B;
        font-size: 0.85rem;
    }
    .customer-table th, .audit-table th {
        background: #FAFAFA;
        color: #71717A;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-align: left;
        text-transform: uppercase;
        border-bottom: 1px solid #E4E4E7;
        padding: 0.65rem 0.9rem;
    }
    .customer-table td, .audit-table td {
        border-bottom: 1px solid #F4F4F5;
        padding: 0.65rem 0.9rem;
        white-space: nowrap;
    }
    .customer-table tbody tr:hover, .audit-table tbody tr:hover { background: #FAFAFA; }
    .customer-table tr:last-child td, .audit-table tr:last-child td { border-bottom: 0; }
    
    /* Risk Badges & Status - Shadcn Badge System */
    .risk-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 0.3rem;
        padding: 0.2rem 0.55rem;
        border-radius: 4px;
        font-weight: 650;
        font-size: 0.75rem;
        letter-spacing: 0.02em;
    }
    .risk-badge-low { background: #F0FDF4; color: #15803D; border: 1px solid #BBF7D0; }
    .risk-badge-medium { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }
    .risk-badge-high { background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; }
    
    .risk-low { color: #15803D; font-weight: 700; }
    .risk-medium { color: #B45309; font-weight: 700; }
    .risk-high { color: #B91C1C; font-weight: 700; }
    
    /* Audit Decision Matrix Elements */
    .audit-tag {
        display: inline-block;
        padding: 0.15rem 0.45rem;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
        font-family: monospace;
    }
    .audit-tag-pass { background: #F0FDF4; color: #166534; border: 1px solid #BBF7D0; }
    .audit-tag-trigger { background: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
    
    /* Empty State */
    .empty-state {
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        margin: 1rem 0;
        padding: 2.75rem 1.5rem;
        text-align: center;
    }
    .empty-state h3 {
        color: #09090B;
        font-size: 1.05rem;
        margin: 0.5rem 0 0.25rem;
        font-weight: 650;
    }
    .empty-state p {
        color: #71717A;
        font-size: 0.88rem;
        margin: 0 auto;
        max-width: 30rem;
        line-height: 1.5;
    }
    .empty-icon {
        align-items: center;
        background: #F4F4F5;
        border-radius: 50%;
        color: #71717A;
        display: flex;
        font-size: 1.4rem;
        height: 3rem;
        justify-content: center;
        margin: 0 auto;
        width: 3rem;
    }
    
    /* Flow Strip (Agents Pipeline) */
    .flow-strip {
        align-items: center;
        background: #FAFAFA;
        border: 1px solid #E4E4E7;
        border-radius: 6px;
        color: #52525B;
        display: flex;
        flex-wrap: wrap;
        font-size: 0.78rem;
        gap: 0.5rem;
        margin: 0.65rem 0 1rem;
        padding: 0.65rem 0.9rem;
    }
    .flow-strip span { font-weight: 600; color: #18181B; }
    .flow-strip b { color: #A1A1AA; }
    
    /* Policyholder Portal Refinements - Clean, Minimalist & Reassuring */
    .portal-hero, .policyholder-hero {
        background: #FFFFFF;
        border-radius: 8px;
        border: 1px solid #E4E4E7;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
    }
    .policyholder-hero-high { border-left: 4px solid #EF4444; }
    .policyholder-hero-medium { border-left: 4px solid #F59E0B; }
    .policyholder-hero-low { border-left: 4px solid #10B981; }
    
    .channel-box, .chat-bubble, .imessage-shot, .whatsapp-shot, .gmail-window {
        background: #FAFAFA;
        border: 1px solid #E4E4E7;
        border-radius: 6px;
        padding: 0.85rem 1rem;
        margin: 0.4rem 0;
        font-size: 0.85rem;
        color: #18181B;
        line-height: 1.5;
        font-family: monospace;
    }
    
    [class*="st-key-forecast_chart_"] {
        background: #FFFFFF;
        border: 1px solid #E4E4E7;
        border-radius: 8px;
        margin: 0.65rem 0;
        padding: 0.75rem;
    }
    
    @media (max-width: 900px) {
        .block-container { padding: 1.25rem 0.75rem 3rem; }
        h1 { font-size: 1.6rem !important; }
        [data-testid="stMetric"] { min-height: 85px; }
        .st-key-analysis_panel, .st-key-customer_panel, .st-key-insured_panel, .st-key-policyholder_panel { padding: 1rem; }
        .telemetry-bar { flex-direction: column; align-items: flex-start; gap: 0.4rem; }
    }
    </style>
    """
