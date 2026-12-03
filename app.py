
import streamlit as st
import pandas as pd
import numpy as np
import re
from io import BytesIO
from pypdf import PdfReader

st.set_page_config(page_title="K-Alert | Analyse financière", page_icon="📊", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1200px;}
[data-testid="stMetric"] {background: rgba(120,120,120,.08); padding: 14px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

LANG = st.sidebar.selectbox("Language / اللغة / Langue", ["العربية", "Français", "English"])
T = {
"العربية": {
"title":"K-Alert | منصة التحليل المالي الذكي",
"sub":"منصة أولية لاستخراج البيانات المالية وتحليلها ومراجعتها",
"company":"معلومات المؤسسة","name":"اسم المؤسسة","sector":"قطاع النشاط","year":"السنة المالية",
"upload":"رفع القوائم المالية PDF","help":"ارفعي ملف الميزانية أو جدول حسابات النتائج بصيغة PDF.",
"manual":"إدخال البيانات المالية يدوياً / مراجعة البيانات المستخرجة",
"assets":"مجموع الأصول","current_assets":"الأصول المتداولة","inventory":"المخزونات",
"cash":"النقديات","current_liab":"الخصوم المتداولة","total_liab":"إجمالي الخصوم",
"equity":"الأموال الخاصة","revenue":"رقم الأعمال","net_income":"النتيجة الصافية",
"analyze":"تحليل الوضعية المالية","liquidity":"نسبة التداول","quick":"نسبة السيولة السريعة",
"debt":"نسبة المديونية","margin":"هامش صافي الربح","report":"التقرير المالي",
"upload_first":"أدخلي البيانات ثم اضغطي على التحليل.","warning":"تنبيه: نتائج استخراج PDF تحتاج مراجعة بشرية قبل اعتمادها.",
"extracted":"النص المستخرج من PDF","download":"تحميل التقرير CSV","no_pdf":"لم يتم رفع ملف PDF.",
"positive":"مؤشر إيجابي","attention":"يحتاج انتباهاً","not_calc":"غير قابل للحساب"
},
"Français": {
"title":"K-Alert | Analyse financière intelligente","sub":"Prototype d'extraction, de contrôle et d'analyse financière",
"company":"Informations de l'entreprise","name":"Nom de l'entreprise","sector":"Secteur","year":"Exercice",
"upload":"Importer les états financiers PDF","help":"Importer le bilan ou le compte de résultat au format PDF.",
"manual":"Saisie / vérification des données financières","assets":"Total actif","current_assets":"Actif courant","inventory":"Stocks",
"cash":"Trésorerie","current_liab":"Passif courant","total_liab":"Total dettes","equity":"Capitaux propres",
"revenue":"Chiffre d'affaires","net_income":"Résultat net","analyze":"Analyser la situation financière",
"liquidity":"Ratio de liquidité générale","quick":"Liquidité réduite","debt":"Taux d'endettement",
"margin":"Marge nette","report":"Rapport financier","upload_first":"Saisissez les données puis lancez l'analyse.",
"warning":"Attention : les données extraites du PDF doivent être vérifiées.",
"extracted":"Texte extrait du PDF","download":"Télécharger le rapport CSV","no_pdf":"Aucun PDF importé.",
"positive":"Point favorable","attention":"À surveiller","not_calc":"Non calculable"
},
"English": {
"title":"K-Alert | Intelligent Financial Analysis","sub":"Initial prototype for financial statement extraction, review and analysis",
"company":"Company information","name":"Company name","sector":"Business sector","year":"Financial year",
"upload":"Upload financial statements PDF","help":"Upload a balance sheet or income statement in PDF format.",
"manual":"Enter / review financial data","assets":"Total assets","current_assets":"Current assets","inventory":"Inventory",
"cash":"Cash","current_liab":"Current liabilities","total_liab":"Total liabilities","equity":"Equity",
"revenue":"Revenue","net_income":"Net income","analyze":"Analyze financial position","liquidity":"Current ratio",
"quick":"Quick ratio","debt":"Debt ratio","margin":"Net profit margin","report":"Financial report",
"upload_first":"Enter data then run the analysis.","warning":"Warning: extracted PDF values must be reviewed.",
"extracted":"Extracted PDF text","download":"Download CSV report","no_pdf":"No PDF uploaded.",
"positive":"Favorable indicator","attention":"Needs attention","not_calc":"Not calculable"
}}
t = T[LANG]

st.title(t["title"])
st.caption(t["sub"])

with st.sidebar:
    st.header(t["company"])
    company = st.text_input(t["name"], "Entreprise Exemple")
    sector = st.selectbox(t["sector"], ["Commerce", "Industrie", "Services", "Construction", "Autre"])
    year = st.number_input(t["year"], min_value=2000, max_value=2100, value=2025, step=1)

st.subheader(t["upload"])
pdf = st.file_uploader(t["help"], type=["pdf"])
pdf_text = ""
if pdf is not None:
    try:
        reader = PdfReader(BytesIO(pdf.getvalue()))
        pdf_text = "\n".join((page.extract_text() or "") for page in reader.pages)
        st.success(f"PDF chargé — {len(reader.pages)} page(s)")
        with st.expander(t["extracted"]):
            st.text_area("PDF text", pdf_text[:20000], height=220)
        if not pdf_text.strip():
            st.warning("Ce PDF semble être scanné (image). L'OCR n'est pas encore activé. Saisissez les montants manuellement.")
    except Exception as e:
        st.error(f"Erreur de lecture PDF : {e}")
else:
    st.info(t["no_pdf"])

st.subheader(t["manual"])
st.caption(t["warning"])

def money(label, key):
    return st.number_input(label, min_value=0.0, value=0.0, step=1000.0, key=key, format="%.2f")

c1, c2, c3 = st.columns(3)
with c1:
    assets = money(t["assets"], "assets")
    current_assets = money(t["current_assets"], "ca")
    inventory = money(t["inventory"], "inventory")
with c2:
    cash = money(t["cash"], "cash")
    current_liab = money(t["current_liab"], "cl")
    total_liab = money(t["total_liab"], "tl")
with c3:
    equity = money(t["equity"], "equity")
    revenue = money(t["revenue"], "revenue")
    net_income = st.number_input(t["net_income"], value=0.0, step=1000.0, key="ni", format="%.2f")

def ratio(num, den):
    return None if den == 0 else num / den

if st.button(t["analyze"], type="primary", use_container_width=True):
    current_ratio = ratio(current_assets, current_liab)
    quick_ratio = ratio(current_assets - inventory, current_liab)
    debt_ratio = ratio(total_liab, assets)
    net_margin = ratio(net_income, revenue)

    st.subheader(t["report"])
    metrics = [
        (t["liquidity"], current_ratio),
        (t["quick"], quick_ratio),
        (t["debt"], debt_ratio),
        (t["margin"], net_margin)
    ]
    cols = st.columns(4)
    for col, (label, val) in zip(cols, metrics):
        col.metric(label, t["not_calc"] if val is None else f"{val:.2%}" if label in [t["debt"], t["margin"]] else f"{val:.2f}")

    findings = []
    if current_ratio is not None:
        findings.append(("Liquidité générale", "Correcte" if current_ratio >= 1 else "Faible",
                         "Les actifs courants couvrent les dettes courantes." if current_ratio >= 1 else "Les actifs courants ne couvrent pas les dettes courantes."))
    if quick_ratio is not None:
        findings.append(("Liquidité réduite", "À surveiller" if quick_ratio < 1 else "Correcte",
                         "La capacité de paiement hors stocks est limitée." if quick_ratio < 1 else "La liquidité hors stocks paraît suffisante selon ce ratio."))
    if debt_ratio is not None:
        findings.append(("Endettement", "Élevé" if debt_ratio > .70 else "Modéré",
                         "Les dettes représentent une part élevée du total actif." if debt_ratio > .70 else "Le taux d'endettement n'est pas supérieur à 70 %."))
    if net_margin is not None:
        findings.append(("Marge nette", "Négative" if net_margin < 0 else "Positive",
                         "L'entreprise enregistre une perte nette." if net_margin < 0 else "Le résultat net est positif par rapport au chiffre d'affaires."))

    if findings:
        st.markdown("### Diagnostic indicatif")
        for name, status, explanation in findings:
            st.write(f"**{name} — {status}**")
            st.write(explanation)
    else:
        st.warning(t["upload_first"])

    data = pd.DataFrame([
        {"Indicateur":"Liquidité générale","Valeur":current_ratio},
        {"Indicateur":"Liquidité réduite","Valeur":quick_ratio},
        {"Indicateur":"Taux d'endettement","Valeur":debt_ratio},
        {"Indicateur":"Marge nette","Valeur":net_margin},
    ])
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button(t["download"], data.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"K-Alert_{year}_rapport.csv", mime="text/csv")

st.divider()
st.caption("K-Alert — Version prototype. Les ratios et seuils sont indicatifs, à interpréter selon le secteur, les normes comptables et les données comparatives.")
