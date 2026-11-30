import html
from datetime import date

import pandas as pd
import streamlit as st

from moduller.pdf_analiz import hedef_eser_hazirla, pdf_kontrol_et, ozet, sonuc_satirlari, kaynakca_kaydi_metni, kanit_raporunu_metinlestir
from moduller.filtre import (
    TUR_GRUPLARI,
    akademisyen_bul,
    atiflari_filtrele,
    doi_link,
    tur_grubu,
    yil_araligi,
    yil_int,
)
from moduller.veri_yukle import atiflari_yukle, yayinlari_yukle

st.set_page_config(page_title="AtıfBul", page_icon="🔷", layout="wide", initial_sidebar_state="expanded")

# ==================================================
# TASARIM: iOS tarzı — mavi, beyaz, gri; açılıp kapanan sol panel, beyaz yuvarlak kartlar, belirgin düğmeler
# ==================================================

st.markdown(
    """
<style>
/* ==================================================
   iOS TEMASI — mavi, beyaz, gri
   ================================================== */
:root {
  --mavi: #0A66CC; --mavi-hover: #0852A3; --mavi-koyu: #0B3D7A; --mavi-acik: #EAF2FD; --mavi-orta: #C9DDF6;
  --zemin: #F2F2F7; --kart: #FFFFFF; --gri: #8E8E93; --gri-acik: #F2F2F7; --gri-orta: #E5E5EA; --gri-cizgi: #D1D1D6; --gri-koyu: #3A3A3C;
  --yazi: #1C1C1E; --yazi2: #5A5A60; --ayrac: #E5E5EA;
  --golge: 0 1px 2px rgba(0,0,0,0.04), 0 8px 24px rgba(0,0,0,0.06);
}
.stApp { background: var(--zemin); color: var(--yazi);
         font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
html { font-size: clamp(14px, 0.25vw + 12.6px, 17px); }
/* Genişlik, sol panelden sonra kalan alana göre hesaplanır (vw değil); iki yanda nefes payı bırakılır. */
.block-container { width: 100%; max-width: 1480px; box-sizing: border-box; margin: 0 auto;
                   padding: 1.4rem clamp(1rem, 2.6vw, 3rem) 3rem; }
header[data-testid="stHeader"] { background: transparent !important; }

[data-testid="stCaptionContainer"] p { font-size: 0.95rem; color: var(--yazi2); }
[data-testid="stWidgetLabel"] p { font-size: 1rem; font-weight: 600; color: var(--yazi); }
.stApp a { color: var(--mavi); font-weight: 600; text-decoration: none; }
.stApp a:hover { text-decoration: underline; }

/* ---------- Sol panel (iOS kenar çubuğu) ---------- */
[data-testid="stSidebar"] { background: rgba(255,255,255,0.94); backdrop-filter: blur(20px); border-right: 1px solid var(--ayrac); box-shadow: none; }
[data-testid="stSidebarContent"] { padding: 0.4rem 0.6rem; }
.marka { display: flex; align-items: center; gap: 0.85rem; padding: 0.4rem 0.4rem 1.2rem; margin-bottom: 1rem; border-bottom: 1px solid var(--ayrac); }
.marka .logo { width: 2.9rem; height: 2.9rem; border-radius: 0.85rem; flex: none; color: #fff;
               background: linear-gradient(180deg, #3D8BFF 0%, #0A66CC 100%); box-shadow: 0 4px 12px rgba(10,102,204,0.30);
               display: flex; align-items: center; justify-content: center; font: 700 2.1rem/1 Georgia, serif; padding-top: 0.55rem; }
.marka .ad { font-size: 1.45rem; font-weight: 800; color: var(--yazi); line-height: 1.1; letter-spacing: -0.02em; }
.marka .slogan { font-size: 0.85rem; color: var(--yazi2); margin-top: 2px; font-weight: 500; }
.menu-etiket { font-size: 0.75rem; font-weight: 600; color: var(--gri); letter-spacing: 0.07em; margin: 0.2rem 0.5rem 0.5rem; }

.st-key-sayfa_menu { background: var(--gri-acik); border-radius: 18px; padding: 6px; margin-bottom: 8px; }
.st-key-sayfa_menu [data-testid="stVerticalBlock"] { gap: 6px; }
.st-key-sayfa_menu button { min-height: 54px !important; border-radius: 13px !important; border: 0 !important; justify-content: flex-start !important; padding: 0 16px !important; }
.st-key-sayfa_menu button p { font-size: 1.08rem !important; font-weight: 600 !important; white-space: nowrap !important; }
.st-key-sayfa_menu button[data-testid="stBaseButton-secondary"] { background: transparent !important; color: var(--yazi) !important; box-shadow: none !important; }
.st-key-sayfa_menu button[data-testid="stBaseButton-secondary"] p { color: var(--yazi) !important; }
.st-key-sayfa_menu button[data-testid="stBaseButton-secondary"]:hover { background: var(--gri-orta) !important; }
.st-key-sayfa_menu button[data-testid="stBaseButton-primary"] { background: var(--mavi) !important; color: #fff !important; box-shadow: 0 4px 12px rgba(10,102,204,0.28) !important; }
.st-key-sayfa_menu button[data-testid="stBaseButton-primary"]:hover { background: var(--mavi-hover) !important; }
.yan-not { font-size: 0.88rem; color: var(--yazi2); background: var(--gri-acik); border-radius: 16px; padding: 13px 15px; margin-top: 1.2rem; line-height: 1.55; }
.yan-not b { color: var(--yazi); }

/* ---------- Büyük sayfa başlığı ---------- */
.buyuk { margin: 0.2rem 0 1.4rem; }
.buyuk h1 { font-size: clamp(2rem, 2.4vw + 1rem, 2.9rem); font-weight: 800; letter-spacing: -0.03em; color: var(--yazi); margin: 0; padding: 0; line-height: 1.1; }
.buyuk p { font-size: 1.12rem; color: var(--yazi2); margin: 0.4rem 0 0; font-weight: 500; }
.adim-seridi { display: flex; flex-wrap: wrap; gap: 8px; margin: 0.8rem 0 0; }
.adim-seridi span { background: #fff; border: 1px solid var(--ayrac); border-radius: 999px; padding: 6px 14px; font-weight: 600; font-size: 0.9rem; color: var(--yazi); }
.adim-seridi b { color: var(--mavi); margin-right: 5px; }

/* ---------- Kartlar ---------- */
[class*="st-key-kart"], .st-key-sonuc_kutu, .st-key-ozet_kutu, .st-key-atif_kutu, .st-key-kayit_kutu, .st-key-ayrinti_kutu {
    background: var(--kart); border-radius: 22px; padding: 26px 28px; box-shadow: var(--golge); border: 1px solid rgba(0,0,0,0.04); }
.st-key-sonuc_kutu, .st-key-ozet_kutu, .st-key-atif_kutu, .st-key-kayit_kutu, .st-key-ayrinti_kutu { padding: 22px 24px; height: 100%; }
.st-key-kart_pdf1 .bolum, .st-key-sonuc_kutu .bolum, .st-key-ozet_kutu .bolum, .st-key-atif_kutu .bolum,
.st-key-kayit_kutu .bolum, .st-key-ayrinti_kutu .bolum { margin-top: 0; padding-top: 0; border-top: 0; }
.sec { display: flex; align-items: center; gap: 12px; font-size: 1.45rem; font-weight: 700; color: var(--yazi); letter-spacing: -0.015em; }
.num { width: 34px; height: 34px; border-radius: 50%; background: var(--mavi); color: #fff;
       display: inline-flex; align-items: center; justify-content: center; font-size: 1.05rem; font-weight: 700; flex: none; }
.secalt { font-size: 0.97rem; color: var(--yazi2); margin: 4px 0 16px 46px; }
.bolum { margin: 22px 0 8px; padding-top: 16px; border-top: 1px solid var(--ayrac); }
.bolum b { display: block; font-size: 1.1rem; color: var(--yazi); font-weight: 700; }
.bolum span { display: block; font-size: 0.92rem; color: var(--yazi2); margin-top: 2px; }

/* ---------- Girdi alanları ---------- */
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border: 1.5px solid var(--gri-cizgi) !important; border-radius: 12px !important; background: #FFFFFF !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within {
    border-color: var(--mavi) !important; box-shadow: 0 0 0 4px rgba(10,102,204,0.16); }
div[data-baseweb="input"] input { font-size: 1rem; }

/* ---------- Düğmeler ---------- */
button { transition: transform .12s ease, box-shadow .15s ease, background .15s ease; }
button:active { transform: scale(0.97); }
button[data-testid="stBaseButton-primary"] {
    background: var(--mavi); color: #fff; border: 0; border-radius: 999px; min-height: 52px; font-weight: 600;
    box-shadow: 0 4px 14px rgba(10,102,204,0.28); }
button[data-testid="stBaseButton-primary"]:hover { background: var(--mavi-hover); color: #fff; }
button[data-testid="stBaseButton-primary"] p { font-size: 1.08rem; font-weight: 600; color: #fff; }
button[data-testid="stBaseButton-primary"]:disabled { background: var(--gri-orta) !important; box-shadow: none; cursor: not-allowed; }
button[data-testid="stBaseButton-primary"]:disabled p { color: var(--gri) !important; }
button[data-testid="stBaseButton-secondary"], .stDownloadButton button {
    background: #fff; color: var(--mavi); border: 1.5px solid var(--mavi-orta); border-radius: 999px; min-height: 48px; font-weight: 600; box-shadow: none; }
button[data-testid="stBaseButton-secondary"]:hover, .stDownloadButton button:hover { background: var(--mavi-acik); color: var(--mavi-koyu); border-color: var(--mavi); }

/* ---------- Eser tablosu ---------- */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] { border-radius: 14px; overflow: hidden; border: 1px solid var(--ayrac); }

/* ---------- Atıf sonuç tablosu ---------- */
.tablo-kap { max-height: clamp(340px, 52vh, 640px); overflow: auto; border-radius: 16px; background: #fff; border: 1px solid var(--ayrac); }
table.tbl { border-collapse: separate; border-spacing: 0; width: 100%; font-size: 0.95rem; }
table.tbl th { position: sticky; top: 0; z-index: 1; background: #F7F8FA; color: var(--yazi2); text-align: left;
               padding: 13px 16px; border-bottom: 1px solid var(--ayrac); font-weight: 600; font-size: 0.86rem; white-space: nowrap; }
table.tbl td { padding: 13px 16px; border-bottom: 1px solid #EFEFF4; vertical-align: top; color: var(--yazi); line-height: 1.45; }
table.tbl tr:last-child td { border-bottom: 0; }
table.tbl tbody tr:hover td { background: #F5F9FE; }
table.tbl td.dar { white-space: nowrap; }
table.tbl td.ilk { font-weight: 600; }
.rozet { display: inline-flex; align-items: center; gap: 5px; padding: 4px 12px; border-radius: 999px; font-weight: 600; font-size: 0.84rem; white-space: nowrap; }
.rozet.ok, .rozet.dolu { background: var(--mavi); color: #fff; }
.rozet.inc { background: #fff; color: var(--gri-koyu); box-shadow: inset 0 0 0 1.5px var(--gri-cizgi); }
.rozet.bos { background: var(--gri-acik); color: var(--gri-koyu); }
.rozet.acik { background: var(--mavi-acik); color: var(--mavi-koyu); }
.tik { color: var(--mavi); font-weight: 800; }
.tik.sari { color: var(--gri); }
.tik.kirmizi { color: var(--gri-koyu); }

/* ---------- Özet kutuları ---------- */
.stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 8px 0; }
.stat { background: var(--gri-acik); border-radius: 18px; padding: 16px 20px; }
.stat.yesil { background: var(--mavi-acik); }
.stat.yesil .d { color: var(--mavi); }
.stat.sari { background: var(--gri-acik); }
.stat.sari .d { color: var(--gri-koyu); }
.stat .e { font-size: 0.9rem; font-weight: 600; color: var(--yazi2); }
.stat .d { font-size: 2rem; font-weight: 800; color: var(--mavi-koyu); line-height: 1.2; word-break: break-word; letter-spacing: -0.02em; }
.stat .a { font-size: 0.88rem; color: var(--yazi2); margin-top: 6px; line-height: 1.4; }

/* ---------- Yıllara göre dağılım ---------- */
.yil-grafik { border-radius: 16px; padding: 0.8rem 1.1rem; background: #fff; border: 1px solid var(--ayrac); }
.yil-satir { display: grid; grid-template-columns: 3.6rem 1fr 2.4rem; gap: 0.8rem; align-items: center; margin: 0.45rem 0; }
.yil-ad { font-weight: 600; color: var(--yazi); }
.yil-cubuk { background: var(--gri-acik); height: 0.9rem; border-radius: 0.45rem; overflow: hidden; display: block; }
.yil-cubuk i { display: block; height: 100%; background: var(--mavi); border-radius: 0.45rem; }
.yil-say { text-align: right; font-weight: 700; color: var(--mavi-koyu); }

/* ---------- Sonuç kutusu ---------- */
.karar { border-radius: 18px; padding: 18px 22px; }
.karar b { display: block; font-size: 1.35rem; margin-bottom: 4px; }
.karar span { font-size: 1rem; line-height: 1.45; }
.k-mavi { background: var(--mavi-acik); color: var(--yazi); }
.k-sari, .k-gri { background: var(--gri-acik); color: var(--yazi); }
.k-kirmizi { background: var(--gri-acik); color: var(--yazi); box-shadow: inset 4px 0 0 var(--gri-koyu); }

/* ---------- Kayıt kartı ve bilgi kutuları ---------- */
.kayit { border-radius: 16px; padding: 14px 18px; margin: 10px 0; background: #fff; border: 1px solid var(--ayrac); }
.kayit .ust { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 8px; font-weight: 600; }
.kayit .metin { font-size: 0.97rem; line-height: 1.55; color: var(--yazi); }
.atif-satir { background: var(--mavi-acik); border-radius: 12px; padding: 12px 16px; margin: 8px 0; font-size: 0.97rem; }
.bilgi { background: var(--gri-acik); border-radius: 14px; padding: 13px 17px; font-size: 0.97rem; line-height: 1.5; color: var(--yazi); }
.bilgi b { color: var(--mavi-koyu); }
.adim { display: flex; gap: 12px; align-items: flex-start; margin: 10px 0; font-size: 1.03rem; color: var(--yazi); }
.adim .n { background: var(--mavi); color: #fff; width: 28px; height: 28px; border-radius: 50%; display: inline-flex;
           align-items: center; justify-content: center; font-weight: 700; flex: none; font-size: 0.9rem; }

/* ---------- Küçük ekranlar ---------- */
@media (max-width: 900px) {
  .block-container { max-width: 100%; padding: 0.8rem 1rem 2rem; }
  [class*="st-key-kart"] { padding: 18px 16px; border-radius: 18px; }
  .sec { font-size: 1.25rem; }
  .secalt { margin-left: 0; }
}
</style>
""",
    unsafe_allow_html=True,
)


def baslik(numara, metin, aciklama=""):
    st.markdown(f'<div class="sec"><span class="num">{numara}</span>{metin}</div>', unsafe_allow_html=True)
    if aciklama:
        st.markdown(f'<div class="secalt">{aciklama}</div>', unsafe_allow_html=True)


def bolum(ad, aciklama=""):
    alt = f"<span>{aciklama}</span>" if aciklama else ""
    st.markdown(f'<div class="bolum"><b>{ad}</b>{alt}</div>', unsafe_allow_html=True)


def adimlar(liste):
    st.markdown(
        "".join(f'<div class="adim"><span class="n">{i}</span><span>{m}</span></div>' for i, m in enumerate(liste, 1)),
        unsafe_allow_html=True,
    )


def e(metin):
    return html.escape(str(metin if metin is not None else ""))


def guvenli_url(url):
    return url if isinstance(url, str) and url.startswith(("http://", "https://")) else ""


def guvenli_tablo(fonksiyon, *args, **kwargs):
    """row_height gibi yeni parametreleri bilmeyen eski Streamlit sürümlerinde de çalışsın."""
    try:
        return fonksiyon(*args, **kwargs)
    except TypeError:
        kwargs.pop("row_height", None)
        return fonksiyon(*args, **kwargs)


def atif_tablosu_html(kayitlar):
    """Atıf sonuçlarını belirgin çizgili, satır sarmalı, tıklanabilir bağlantılı tablo olarak çizer."""
    satirlar = []
    for a in kayitlar:
        doi = guvenli_url(doi_link(a["doi"]))
        doi_hucre = f'<a href="{e(doi)}" target="_blank" rel="noopener">{e(doi.replace("https://doi.org/", ""))}</a>' if doi else "—"
        kanit = guvenli_url(a["kanit_url"])
        kanit_hucre = f'<a href="{e(kanit)}" target="_blank" rel="noopener">Kaynağı aç</a>' if kanit else "—"
        dogrulandi = a["durum"] == "Doğrulandı"
        rozet = (f'<span class="rozet ok">✔ {e(a["durum"])}</span>' if dogrulandi
                 else f'<span class="rozet inc">● {e(a["durum"])}</span>')
        yil = yil_int(a["yil"])
        satirlar.append(
            "<tr>"
            f'<td class="ilk">{e(a["atif_yapan_eser"])}</td>'
            f'<td class="dar">{e(yil) if yil else "—"}</td>'
            f'<td class="dar">{e(a["atif_yapan_tur"])}</td>'
            f'<td class="dar">{doi_hucre}</td>'
            f'<td class="dar">{kanit_hucre}</td>'
            f'<td class="dar">{rozet}</td>'
            f'<td>{e(a["atif_alan_yayin"])}</td>'
            f'<td class="dar">{e(a["oz_atif"])}</td>'
            "</tr>"
        )
    baslik_satiri = "".join(
        f"<th>{h}</th>" for h in ("Atıf yapan eser", "Yıl", "Tür", "DOI", "Kanıt", "Durum", "Atıf alan eser", "Öz-atıf")
    )
    return f'<div class="tablo-kap"><table class="tbl"><thead><tr>{baslik_satiri}</tr></thead><tbody>{"".join(satirlar)}</tbody></table></div>'


def yil_dagilimi_html(kayitlar):
    """Atıf yapan eserlerin yayın yılına göre atıf sayısını yatay çubuklarla gösterir."""
    sayac = {}
    for a in kayitlar:
        y = yil_int(a["yil"])
        sayac[y] = sayac.get(y, 0) + 1
    if not sayac:
        return ""
    enb = max(sayac.values())
    satirlar = []
    for y in sorted(k for k in sayac if k is not None):
        genislik = max(6, round(100 * sayac[y] / enb))
        satirlar.append(
            f'<div class="yil-satir"><span class="yil-ad">{y}</span>'
            f'<span class="yil-cubuk"><i style="width:{genislik}%"></i></span><span class="yil-say">{sayac[y]}</span></div>'
        )
    if None in sayac:
        genislik = max(6, round(100 * sayac[None] / enb))
        satirlar.append(
            f'<div class="yil-satir"><span class="yil-ad">Yıl yok</span>'
            f'<span class="yil-cubuk"><i style="width:{genislik}%"></i></span><span class="yil-say">{sayac[None]}</span></div>'
        )
    return f'<div class="yil-grafik">{"".join(satirlar)}</div>'


def stat_kutulari(liste):
    """liste: [(etiket, değer, açıklama)] — metin kesilmez, gerekirse alt satıra iner."""
    kutular = "".join(
        f'<div class="stat {e(k[0]) if k else ""}"><div class="e">{e(et)}</div><div class="d">{e(d)}</div>'
        + (f'<div class="a">{e(a)}</div>' if a else "")
        + "</div>"
        for et, d, a, *k in liste
    )
    st.markdown(f'<div class="stat-grid">{kutular}</div>', unsafe_allow_html=True)


# ==================================================
# VERİ
# ==================================================

try:
    yayinlar = yayinlari_yukle()
    atiflar = atiflari_yukle()
except FileNotFoundError:
    st.error("Veri dosyası bulunamadı: veri/arayuz_verisi.json. Dosyanın 'veri' klasöründe olduğundan emin olun.")
    st.stop()
except ValueError:
    st.error("veri/arayuz_verisi.json okunamadı (dosya bozuk veya eksik). Emine'den güncel dosyayı isteyin.")
    st.stop()
except Exception as hata:
    st.error(f"Veri yüklenirken beklenmeyen bir hata oluştu: {hata}")
    st.stop()

if not yayinlar:
    st.warning("Veri dosyasında yayın bulunamadı.")
    st.stop()

if "sayfa" not in st.session_state:
    st.session_state.sayfa = "Atıf Analizi"

with st.sidebar:
    st.markdown(
        '<div class="marka"><div class="logo">&ldquo;</div>'
        '<div><div class="ad">AtıfBul</div><div class="slogan">Atıfları kanıtıyla bulun</div></div></div>'
        '<div class="menu-etiket">SAYFALAR</div>',
        unsafe_allow_html=True,
    )
    with st.container(key="sayfa_menu"):
        if st.button("Atıf Analizi", type="primary" if st.session_state.sayfa == "Atıf Analizi" else "secondary", width="stretch", key="menu_atif", icon=":material/format_quote:"):
            st.session_state.sayfa = "Atıf Analizi"
            st.rerun()
        if st.button("PDF Analizi", type="primary" if st.session_state.sayfa == "PDF Analizi" else "secondary", width="stretch", key="menu_pdf", icon=":material/picture_as_pdf:"):
            st.session_state.sayfa = "PDF Analizi"
            st.rerun()
    st.markdown(
        '<div class="yan-not"><b>Atıf Analizi:</b> bir akademisyenin eserlerine yapılan atıfları listeler.<br><br>'
        '<b>PDF Analizi:</b> yüklediğiniz belgede hedef eserin kaynakçada ve metinde geçip geçmediğine bakar.</div>',
        unsafe_allow_html=True,
    )

sayfa = st.session_state.sayfa
if sayfa == "Atıf Analizi":
    st.markdown(
        '<div class="buyuk"><h1>Atıf Analizi</h1><p>Akademisyeni bulun, eserleri seçin, atıfları kanıtlarıyla görün.</p>'
        '<div class="adim-seridi"><span><b>1</b>Akademisyen</span><span><b>2</b>Eser ve yıl</span><span><b>3</b>Atıflar</span></div></div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<div class="buyuk"><h1>PDF Analizi</h1><p>Bir belgede hedef eserin kaynakçada ve metin içinde geçip geçmediğini kontrol edin.</p>'
        '<div class="adim-seridi"><span><b>1</b>Hedef eser</span><span><b>2</b>PDF yükle</span><span><b>3</b>Sonuç</span></div></div>',
        unsafe_allow_html=True,
    )

# Sayfa değişince ekranda olmayan kutuların değerleri Streamlit tarafından silinir.
# Değerleri her çalıştırmada kendilerine yeniden yazarak korunmalarını sağlıyoruz.
_KORUNAN = ("ad_kutu", "kurum_kutu", "kisi_secimi", "tur_", "tumunu_sec", "ybas_", "ybit_", "oz_gizle", "hedef_secim", "yazar_")
for _anahtar in list(st.session_state.keys()):
    if str(_anahtar).startswith(_KORUNAN):
        st.session_state[_anahtar] = st.session_state[_anahtar]

# ==================================================
# SEKME 1: ATIF ANALİZİ
# ==================================================

if sayfa == "Atıf Analizi":

    # ---------- 1) Akademisyen (tam genişlik) ----------
    with st.container(key="kart_kisi"):
        baslik(1, "Akademisyeni bulun", "Adı ve kurumu yazın, ardından 'Akademisyeni ara' düğmesine basın.")

        k1, k2, k3 = st.columns([4, 4, 2], vertical_alignment="bottom")
        st.session_state.setdefault("ad_kutu", "Remzi Başar")
        ad = k1.text_input("Akademisyen adı", placeholder="Örn. Remzi Başar", key="ad_kutu")
        kurum = k2.selectbox("Kurum", ["Tüm kurumlar", "Düzce Üniversitesi"], key="kurum_kutu")
        if k3.button("Akademisyeni ara", type="primary", width="stretch"):
            st.session_state.adaylar = akademisyen_bul(ad, kurum)
            st.session_state.pop("arama", None)

        adaylar = st.session_state.get("adaylar")
        secilen_kisi = None

        if adaylar is None:
            st.caption("Henüz arama yapılmadı.")
        elif not adaylar:
            st.warning("Bu sürümde veri yalnızca Remzi Başar için hazır. Adı veya kurumu değiştirin.")
        else:
            if st.session_state.get("kisi_secimi", 0) >= len(adaylar):
                st.session_state.kisi_secimi = 0
            secim = st.radio(
                "Doğru kişiyi seçin",
                key="kisi_secimi",
                options=list(range(len(adaylar))),
                format_func=lambda i: f"{adaylar[i]['ad']} · {adaylar[i]['kurum']} · {len(yayinlar)} yayın",
                horizontal=True,
            )
            secilen_kisi = adaylar[secim]

    st.write("")
    sol, sag = st.container(), st.container()

    # ---------- 2) Tür, eser ve yıl seçimi ----------
    secili_idler = set()
    adaylar_atif, ymin, ymax = [], None, None
    bas_yil, bit_yil, oz_gizle = 0, 9999, False
    bul = False

    with sol:
        with st.container(key="kart_eser"):
            baslik(2, "Eseri ve yılı seçin", "Eser türünü seçin, tablodan eser işaretleyin, yıl aralığını belirleyin.")

            if not secilen_kisi:
                st.markdown('<div class="bilgi">Önce yukarıdan akademisyeni arayıp seçin. Eser listesi burada görünecek.</div>', unsafe_allow_html=True)
            else:
                bolum("Eser türü", "İstediğiniz türleri işaretleyin; liste buna göre daralır.")
                kutular = st.columns(4)
                for t in TUR_GRUPLARI:
                    st.session_state.setdefault(f"tur_{t}", t != "Diğer")
                secili_turler = [
                    t for t, k in zip(TUR_GRUPLARI, kutular)
                    if k.checkbox(t, key=f"tur_{t}")
                ]
                liste = [y for y in yayinlar if tur_grubu(y["tur"]) in secili_turler]

                if not liste:
                    st.info("Seçilen türlerde eser yok. Bir tür daha işaretleyin.")
                else:
                    bolum("Eser listesi", f"{len(liste)} eser listelendi. Atıflarını görmek istediklerinizin 'Seç' kutusunu işaretleyin.")
                    st.session_state.setdefault("tumunu_sec", False)
                    st.session_state.setdefault("secili_eserler", set())
                    tumu = st.checkbox("Tümünü seç", key="tumunu_sec")
                    kayit = st.session_state.secili_eserler
                    liste_idleri = {y["id"] for y in liste}
                    if tumu != st.session_state.get("tumu_onceki", False):
                        st.session_state.tumu_onceki = tumu
                        kayit = (kayit | liste_idleri) if tumu else (kayit - liste_idleri)
                        st.session_state.secili_eserler = kayit
                        st.session_state.tablo_surum = st.session_state.get("tablo_surum", 0) + 1

                    tablo = pd.DataFrame([
                        {"Seç": y["id"] in kayit, "Başlık": y["baslik"], "Tür": y["tur"], "Yıl": yil_int(y["yil"])}
                        for y in liste
                    ])
                    duzenlenen = guvenli_tablo(
                        st.data_editor,
                        tablo,
                        hide_index=True,
                        disabled=["Başlık", "Tür", "Yıl"],
                        height=430,
                        row_height=42,
                        key=f"eser_tablosu_{st.session_state.get('tablo_surum', 0)}_{'-'.join(secili_turler)}",
                        column_config={
                            "Seç": st.column_config.CheckboxColumn("Seç", width="small"),
                            "Başlık": st.column_config.TextColumn("Başlık", width="large"),
                            "Tür": st.column_config.TextColumn("Tür", width="small"),
                            "Yıl": st.column_config.NumberColumn("Yıl", format="%d", width="small"),
                        },
                    )
                    secili_idler = {liste[i]["id"] for i in duzenlenen.index[duzenlenen["Seç"]]}
                    st.session_state.secili_eserler = (kayit - liste_idleri) | secili_idler
                    st.markdown(f"**Seçili eser:** {len(secili_idler)} / {len(liste)}")

                    bolum("Atıf yılı aralığı", "Atıf yapan eserlerin yayın yılı. Varsayılan yıllar seçtiğiniz eserlere göre gelir, istediğiniz yılı yazabilirsiniz.")
                    adaylar_atif = [a for a in atiflar if a["atif_alan_yayin_id"] in secili_idler]
                    ymin, ymax = yil_araligi(adaylar_atif) if adaylar_atif else (None, None)
                    if not secili_idler:
                        st.caption("Önce yukarıdaki tablodan en az bir eser işaretleyin.")
                    elif not adaylar_atif:
                        st.caption("Seçilen eserlere yapılmış atıf yok.")
                    elif ymin is None:
                        st.caption("Atıfların yılı bilinmiyor; yıl filtresi uygulanmayacak.")

                    y1, y2, y3 = st.columns([2, 2, 3], vertical_alignment="bottom")
                    if ymin is None:
                        y1.number_input("Başlangıç yılı", value=None, placeholder="—", disabled=True, key="ybas_bos")
                        y2.number_input("Bitiş yılı", value=None, placeholder="—", disabled=True, key="ybit_bos")
                    else:
                        st.session_state.setdefault(f"ybas_{ymin}_{ymax}", ymin)
                        st.session_state.setdefault(f"ybit_{ymin}_{ymax}", ymax)
                        bas_yil = y1.number_input(
                            "Başlangıç yılı", min_value=1950, max_value=date.today().year,
                            step=1, format="%d", key=f"ybas_{ymin}_{ymax}",
                        )
                        bit_yil = y2.number_input(
                            "Bitiş yılı", min_value=1950, max_value=date.today().year,
                            step=1, format="%d", key=f"ybit_{ymin}_{ymax}",
                        )
                        if bit_yil < bas_yil:
                            st.warning("Bitiş yılı, başlangıç yılından küçük olamaz.")
                    st.session_state.setdefault("oz_gizle", False)
                    oz_gizle = y3.checkbox("Öz-atıfları gizle", help="Hocanın kendi eserine yaptığı atıflar", key="oz_gizle")

                    st.write("")
                    bul = st.button(
                        "Atıfları bul", type="primary", width="stretch",
                        disabled=(not secili_idler) or (ymin is not None and bit_yil < bas_yil),
                    )
                    if bul:
                        st.session_state.arama = {
                            "idler": sorted(secili_idler),
                            "bas": int(bas_yil), "bit": int(bit_yil), "oz": bool(oz_gizle),
                        }

    # ---------- 3) Atıflar ----------
    with sag:
        with st.container(key="kart_sonuc"):
            baslik(3, "Atıflar", "Soldaki seçimlere göre bulunan atıflar burada listelenir.")
            arama = st.session_state.get("arama")

            if not secilen_kisi or arama is None:
                st.markdown('<div class="bolum"><b>Nasıl kullanılır?</b></div>', unsafe_allow_html=True)
                adimlar([
                    "Akademisyenin adını yazıp <b>Akademisyeni ara</b>'ya basın.",
                    "Eser türünü seçin ve tablodan bir ya da birkaç <b>eser işaretleyin</b>.",
                    "İsterseniz <b>atıf yılı aralığını</b> ve öz-atıf seçeneğini ayarlayın.",
                    "<b>Atıfları bul</b> düğmesine basın. Sonuçlar bu alanda görünür.",
                ])
                st.markdown(
                    '<div class="bilgi"><b>İpucu:</b> Sonuç tablosundaki DOI ve "Kaynağı aç" bağlantılarına tıklayarak '
                    "atıfın kaynağını doğrudan açabilirsiniz.</div>",
                    unsafe_allow_html=True,
                )
            else:
                guncel = {"idler": sorted(secili_idler), "bas": int(bas_yil), "bit": int(bit_yil), "oz": bool(oz_gizle)}
                if secili_idler and guncel != arama:
                    st.warning("Seçimi veya yılları değiştirdiniz. Güncel sonuç için soldaki **Atıfları bul** düğmesine tekrar basın.")

                idler = set(arama["idler"])
                gosterilen = atiflari_filtrele(atiflar, idler, arama["bas"], arama["bit"], arama["oz"])
                yil_metni = "tüm yıllar" if arama["bit"] == 9999 else f"{arama['bas']}–{arama['bit']}"
                bolum("Özet", f"{len(idler)} eser · {yil_metni}" + (" · öz-atıflar gizli" if arama["oz"] else ""))
                stat_kutulari([
                    ("Bulunan atıf", len(gosterilen), "Seçime uyan toplam atıf"),
                    ("Doğrulandı", sum(a["durum"] == "Doğrulandı" for a in gosterilen), "Kaynakça kanıtıyla kontrol edildi", "yesil"),
                    ("İncelenmeli", sum(a["durum"] == "İncelenmeli" for a in gosterilen), "Yalnızca OpenAlex ilişkisi var", "sari"),
                ])

                if gosterilen:
                    bolum("Yıllara göre dağılım", "Atıf yapan eserlerin yayın yılına göre atıf sayısı.")
                    st.markdown(yil_dagilimi_html(gosterilen), unsafe_allow_html=True)

                bolum("Atıf tablosu", "Satırlar sarılır, yazılar kesilmez. DOI ve Kanıt sütunlarındaki bağlantılar yeni sekmede açılır.")
                if not gosterilen:
                    st.info(f"Seçtiğiniz yıl aralığında ({yil_metni}) atıf yok. Yıl aralığını değiştirip tekrar deneyin ya da başka eser seçin." if arama["bit"] != 9999 else "Bu seçimde atıf yok. Başka eser seçin.")
                else:
                    st.markdown(atif_tablosu_html(gosterilen), unsafe_allow_html=True)

                    sonuc = pd.DataFrame([
                        {
                            "Atıf yapan eser": a["atif_yapan_eser"], "Tür": a["atif_yapan_tur"],
                            "Yıl": yil_int(a["yil"]), "Atıf alan eser": a["atif_alan_yayin"],
                            "DOI": doi_link(a["doi"]), "Kanıt": a["kanit_url"] or "",
                            "Durum": a["durum"], "Öz-atıf": a["oz_atif"],
                        }
                        for a in gosterilen
                    ])
                    st.write("")
                    st.download_button(
                        "CSV indir", sonuc.to_csv(index=False).encode("utf-8-sig"),
                        file_name="atifbul_sonuclari.csv", mime="text/csv",
                    )

# ==================================================
# SEKME 2: PDF ANALİZİ
# ==================================================

TIK_HTML = '<span class="tik">✔</span> '
ETIKET_SINIFI = {"Güçlü": "dolu", "Olası": "acik"}
KARAR_SINIFI = {"basari": "k-mavi", "uyari": "k-sari", "bilgi": "k-gri", "hata": "k-kirmizi"}

KAYNAKCA_METNI = {
    "eslesti": ("Var", "Hedef eser, belgenin kaynakça bölümünde tek bir kayıtla eşleşti."),
    "incelenmeli": ("İncele", "Olası bir kayıt ya da birden fazla aday var. Aşağıdaki kayıtları elle kontrol edin."),
    "eslesmedi": ("Yok", "Kaynakça kayıtlarında hedef eser bulunamadı."),
}
METIN_ICI_METNI = {
    "bulundu": ("Var", "Metnin içinde hedef esere ait bir atıf (Yazar, Yıl) bulundu."),
    "incelenmeli": ("İncele", "Metinde olası bir atıf var ama kesin değil."),
    "bulunamadi": ("Yok", "Metin içinde hedef esere atıf bulunamadı."),
}

if sayfa == "PDF Analizi":

    # ---------- Girdiler: üç sütun, yan yana ----------
    with st.container(key="kart_pdf1"):
        cA, cB, cC = st.columns([4, 3, 4], gap="large")

        with cA:
            bolum("A. Hedef eser", "Hocanın hangi yayınına atıf arandığını seçin.")
            indeks = next(
                (i for i, y in enumerate(yayinlar)
                 if "KURUMSAL KAYNAK PLANLAMASI" in y["baslik"].upper() and "VIKOR" in y["baslik"].upper()), 0)
            st.session_state.setdefault("hedef_secim", indeks)
            sec = st.selectbox(
                "Hedef eser", options=list(range(len(yayinlar))), key="hedef_secim",
                format_func=lambda i: f"{yayinlar[i]['baslik'][:70]} ({yil_int(yayinlar[i]['yil']) or '?'})",
                label_visibility="collapsed",
            )
            hedef_y = yayinlar[sec]
            st.markdown(
                f'<div class="bilgi"><b>Seçilen eser:</b> {e(hedef_y["baslik"])} ({e(yil_int(hedef_y["yil"]) or "yıl bilinmiyor")})</div>',
                unsafe_allow_html=True,
            )

        with cB:
            bolum("B. Yazarlar", "Metin içi atıf araması için tam 2 yazar gerekir.")
            st.session_state.setdefault(f"yazar_{sec}", ", ".join(hedef_y["yazarlar"]))
            yazar_metni = st.text_input(
                "Yazarlar (virgülle ayırın)", key=f"yazar_{sec}", label_visibility="collapsed",
            )
            yazarlar = [a.strip() for a in yazar_metni.split(",") if a.strip()]
            if len(yazarlar) != 2:
                st.info("Bu eserde 2 yazar yok. Kaynakça eşleşmesi yapılır, metin içi atıf araması yapılamaz.")

        with cC:
            bolum("C. PDF dosyası", "Metni seçilebilen (taranmamış) bir PDF olmalı.")
            yuklenen = st.file_uploader("PDF dosyası", type=["pdf"], label_visibility="collapsed")
            dosya = st.session_state.get("pdf_dosya")
            if yuklenen is not None and (dosya is None or dosya["ad"] != yuklenen.name or dosya["boyut"] != yuklenen.size):
                dosya = {"ad": yuklenen.name, "boyut": yuklenen.size, "bayt": yuklenen.getvalue()}
                st.session_state.pdf_dosya = dosya
            if dosya is not None:
                st.markdown(
                    f'<div class="bilgi"><b>Yüklenen dosya:</b> {e(dosya["ad"])} ({dosya["boyut"] / 1_000_000:.1f} MB)</div>',
                    unsafe_allow_html=True,
                )

        st.write("")
        calistir = st.button("PDF'i analiz et", type="primary", width="stretch", disabled=dosya is None)

        if calistir and dosya is not None:
            hedef = hedef_eser_hazirla(hedef_y["baslik"], yazarlar, yil_int(hedef_y["yil"]), hedef_y["doi"])
            try:
                with st.spinner("PDF okunuyor, büyük tezlerde bir iki dakika sürebilir..."):
                    st.session_state.pdf_rapor = pdf_kontrol_et(dosya["bayt"], hedef)
                    st.session_state.pdf_ad = dosya["ad"]
            except ModuleNotFoundError:
                st.session_state.pdf_rapor = None
                st.error("PDF okuyucu kurulu değil. Terminalde şunu çalıştırın: python -m pip install pymupdf")
            except Exception as hata:
                st.session_state.pdf_rapor = None
                st.error(f"PDF işlenemedi: {hata}")

    st.write("")

    # ---------- Sonuçlar: kartlar ızgarada ----------
    rapor = st.session_state.get("pdf_rapor")

    if not rapor:
        with st.container(key="kart_pdf_bos"):
            baslik(3, "Sonuç ve kanıt", "Analiz bittiğinde sonuçlar kartlar halinde burada görünür.")
            adimlar([
                "Yukarıdan <b>hedef eseri</b> seçin ve yazarları kontrol edin.",
                "<b>PDF dosyasını</b> yükleyin.",
                "<b>PDF'i analiz et</b> düğmesine basın.",
            ])
            st.markdown(
                '<div class="bilgi"><b>Sonuç şu kartlardan oluşur:</b> Sonuç, Özet (kaynakçada ve metin içinde bulundu mu), '
                "Metin içi atıf, Kaynakça kaydı ve Ayrıntılı rapor.</div>",
                unsafe_allow_html=True,
            )
    else:
        tur, ana, aciklama = ozet(rapor)
        st.markdown(f'<div class="bilgi"><b>İncelenen belge:</b> {e(st.session_state.get("pdf_ad", ""))}</div>', unsafe_allow_html=True)
        st.write("")

        r1, r2 = st.columns([5, 6], gap="large")
        with r1:
            with st.container(key="sonuc_kutu"):
                bolum("Sonuç", "Belgede neyin bulunduğu, sırayla.")
                if tur == "hata":
                    st.markdown(f'<div class="karar {KARAR_SINIFI[tur]}"><b>{e(ana)}</b><span>{e(aciklama)}</span></div>', unsafe_allow_html=True)
                else:
                    simgeler = {
                        "var": '<span class="tik">✔</span>', "olasi": '<span class="tik sari">●</span>',
                        "yok": '<span class="tik kirmizi">✖</span>', "bilgi": "•",
                    }
                    st.markdown(
                        '<div class="karar k-mavi" style="padding:14px 22px">'
                        + "".join(
                            f'<div style="font-size:1.05rem;line-height:1.7"><b style="display:inline;font-size:1.05rem">{simgeler[ik]} {e(et)}:</b> {e(me)}</div>'
                            for ik, et, me in sonuc_satirlari(rapor)
                        ) + '</div>',
                        unsafe_allow_html=True,
                    )

        with r2:
            with st.container(key="ozet_kutu"):
                bolum("Özet", "Hedef eser belgenin neresinde bulundu?")
                kay = KAYNAKCA_METNI.get(rapor["hedef_eser_kimligi_sonucu"]["durum"], ("Belirsiz", "Kaynakça güvenilir biçimde okunamadı."))
                met = METIN_ICI_METNI.get(rapor["hedef_metin_ici_atif_sonucu"]["durum"], ("Belirsiz", "Metin içi atıf araması yapılamadı (örneğin hedefin 2 yazarı yoktur)."))

                def _tikli(d):
                    return f"✔ {d}" if d == "Var" else d

                stat_kutulari([
                    ("Kaynakçada", _tikli(kay[0]), kay[1], "yesil" if kay[0] == "Var" else ""),
                    ("Metin içinde", _tikli(met[0]), met[1], "yesil" if met[0] == "Var" else ""),
                    ("Sayfa sayısı", rapor["pdf_sayfa_sayisi"] or "-", "İncelenen belgenin toplam PDF sayfası."),
                ])

        st.write("")
        r3, r4 = st.columns(2, gap="large")
        with r3:
            with st.container(key="atif_kutu"):
                bolum("Metin içi atıf", "Ana metinde hedef esere yapılan atıf. Sayfa numarası PDF sırasına göredir.")
                gorulen, atif_satirlari = set(), []
                for ad_ in rapor["hedef_metin_ici_atif_sonucu"].get("adaylar", []) + [
                        b for b in rapor["hedef_baglanti_sonucu"].get("baglantilar", [])]:
                    metin_ = ad_.get("ham_atif_metni")
                    sayfa_ = ad_.get("pdf_sayfa")
                    if metin_ and (sayfa_, metin_) not in gorulen:
                        gorulen.add((sayfa_, metin_))
                        atif_satirlari.append(f'<div class="atif-satir"><b><span class="tik">✔</span> PDF sayfa {e(sayfa_)}:</b> {e(metin_)}</div>')
                if atif_satirlari:
                    st.markdown("".join(atif_satirlari), unsafe_allow_html=True)
                else:
                    st.markdown('<div class="bilgi">Metin içinde hedef esere ait atıf bulunamadı.</div>', unsafe_allow_html=True)

        with r4:
            with st.container(key="kayit_kutu"):
                bolum("Kaynakça kaydı", "Kaynakçadaki aday kayıtlar. En güçlü eşleşme en üstte.")
                kayitlar = kaynakca_kaydi_metni(rapor)
                if kayitlar:
                    st.markdown(
                        "".join(
                            f'<div class="kayit"><div class="ust"><span>{TIK_HTML if etiket.split()[0] == "Güçlü" else ""}Kayıt {e(kid)} · PDF sayfa {e(sayfa)}</span>'
                            f'<span class="rozet {ETIKET_SINIFI.get(etiket.split()[0], "bos")}">{e(etiket.split(":")[0])}</span></div>'
                            f'<div class="metin">{e(metin)}</div>'
                            f'<div style="margin-top:6px;font-size:14px;color:#52525B">{e(etiket.split(":", 1)[1].strip() if ":" in etiket else "")}</div></div>'
                            for kid, sayfa, metin, etiket in kayitlar
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown('<div class="bilgi">Kaynakçada hedef esere benzeyen bir kayıt bulunamadı.</div>', unsafe_allow_html=True)

        if rapor["bibliyografik_farkliliklar"]:
            st.info(f"Künye farkı: {len(rapor['bibliyografik_farkliliklar'])} noktada fark var (ayrıntılı raporda).")

        st.write("")
        with st.container(key="ayrinti_kutu"):
            bolum("Ayrıntılı rapor", "Aşamalar, boş sayfalar ve elle incelenecek noktalar. Raporlama ve hata arama için.")
            with st.expander("Ayrıntılı raporu göster"):
                st.text_area(
                    "Rapor", value=kanit_raporunu_metinlestir(rapor), height=360,
                    disabled=True, label_visibility="collapsed",
                )
            st.caption("PDF sayfa numarası, belgenin üzerindeki basılı sayfa numarasından farklı olabilir.")