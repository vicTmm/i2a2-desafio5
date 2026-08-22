def theme_css() -> str:
    """Return the light-only Clima Seguro design system."""
    return """
    <style>
    :root { color-scheme: light only; }
    .stApp, [data-testid="stAppViewContainer"] { background: #F4F6F8; color: #101828; }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1440px; padding: 2.5rem 3rem 4rem; }
    h1 { color: #101828 !important; font-size: 2.35rem !important; letter-spacing: -.035em !important; }
    .subtitle { color: #475467; font-size: 1rem; margin: -.55rem 0 1.75rem; }
    [data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E4E7EC; border-radius: 14px; min-height: 118px; padding: 1.15rem 1.25rem; box-shadow: none; }
    [data-testid="stMetricLabel"] { color: #475467; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #101828; font-weight: 700; letter-spacing: -.03em; }
    .st-key-analysis_panel, .st-key-customer_panel { background: #FFFFFF; border: 1px solid #E4E7EC; border-radius: 14px; margin-top: 1.25rem; padding: 1.5rem; box-shadow: none; }
    .st-key-customer_panel { margin-top: 1rem; }
    .st-key-analysis_panel h3 { margin-bottom: 1.1rem; }
    [data-testid="stButtonGroup"] { background: transparent; }
    [data-testid="stButtonGroup"] button { background: #FFFFFF !important; border-color: #D0D5DD !important; color: #344054 !important; min-height: 40px; }
    [data-testid="stButtonGroup"] button[aria-pressed="true"] { background: #EEF4FF !important; border-color: #155EEF !important; color: #1849A9 !important; font-weight: 650; }
    [data-testid="stButtonGroup"] button:hover { border-color: #155EEF !important; color: #1849A9 !important; }
    [data-baseweb="select"] > div { background: #FFFFFF; border-color: #D0D5DD; border-radius: 10px; color: #101828; }
    [data-baseweb="select"] > div:focus-within { border-color: #155EEF; box-shadow: 0 0 0 3px rgba(21, 94, 239, .14); }
    div.stButton > button[kind="primary"] { background: #155EEF; border: 1px solid #155EEF; border-radius: 10px; box-shadow: none; color: #FFFFFF; font-weight: 650; min-height: 42px; }
    div.stButton > button[kind="primary"]:hover { background: #004EEB; border-color: #004EEB; }
    div.stButton > button:focus { box-shadow: 0 0 0 3px rgba(21, 94, 239, .18); }
    .demo-notice { background: #EFF8FF; border: 1px solid #B2DDFF; border-left: 4px solid #1570EF; border-radius: 8px; color: #1849A9; line-height: 1.45; margin: .75rem 0; padding: .8rem 1rem; }
    [data-testid="stAlert"] { background: #EFF8FF !important; border-color: #B2DDFF !important; }
    [data-testid="stAlert"] * { color: #1849A9 !important; }
    .customer-table-wrap { overflow-x: auto; border: 1px solid #E4E7EC; border-radius: 10px; }
    .customer-table { width: 100%; border-collapse: collapse; background: #FFFFFF; color: #101828; }
    .customer-table th { background: #F9FAFB; color: #475467; font-size: .72rem; letter-spacing: .05em; text-align: left; text-transform: uppercase; }
    .customer-table th, .customer-table td { border-bottom: 1px solid #EAECF0; padding: .8rem 1rem; white-space: nowrap; }
    .customer-table tbody tr:hover { background: #F9FAFB; }
    .customer-table tr:last-child td { border-bottom: 0; }
    .risk-low { color: #079455; font-weight: 800; }
    .risk-medium { color: #DC6803; font-weight: 800; }
    .risk-high { color: #D92D20; font-weight: 800; }
    .empty-state { background: #FFFFFF; border: 1px solid #E4E7EC; border-radius: 14px; margin: 1rem 0; padding: 2.75rem 1.5rem; text-align: center; }
    .empty-state h3 { color: #101828; font-size: 1.05rem; margin: .75rem 0 .35rem; }
    .empty-state p { color: #667085; font-size: .9rem; margin: 0 auto; max-width: 32rem; }
    .empty-icon { align-items: center; background: #F2F4F7; border-radius: 999px; color: #667085; display: flex; font-size: 1.8rem; height: 3.5rem; justify-content: center; margin: 0 auto; width: 3.5rem; }
    .flow-strip { align-items: center; background: #F9FAFB; border: 1px solid #EAECF0; border-radius: 10px; color: #344054; display: flex; flex-wrap: wrap; font-size: .8rem; gap: .6rem; margin: .75rem 0 1rem; padding: .75rem 1rem; }
    .flow-strip span { font-weight: 600; }
    .flow-strip b { color: #98A2B3; }
    @media (max-width: 900px) {
        .block-container { padding: 1.5rem 1rem 3rem; }
        h1 { font-size: 2rem !important; }
        [data-testid="stMetric"] { min-height: 100px; }
        .st-key-analysis_panel, .st-key-customer_panel { padding: 1rem; }
    }
    </style>
    """
