"""Ajoute une page de garde, un sommaire et les numéros de page aux documents Word.
Usage : python3 cover.py   (traite les fichiers 01 à 07 du dossier courant)"""
import os, copy
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "img", "logo-512.png")
NUIT = "0E2260"
DOCS = {
 "01_Document_de_vision.docx": ("Document de vision", "Pourquoi Deliver-A existe et où il va"),
 "02_Charte_du_projet.docx": ("Charte du projet", "Autorisation, périmètre, gouvernance et engagements"),
 "03_Cahier_des_charges.docx": ("Cahier des charges", "Besoins fonctionnels et non fonctionnels"),
 "04_Document_technique.docx": ("Document technique", "Architecture, données, sécurité et exploitation"),
 "05_Plan_du_projet.docx": ("Plan du projet", "Phases, livrables, calendrier, équipe, risques et suivi"),
 "06_Conception_v2.docx": ("Conception v2", "Approche Supabase et site installable"),
 "07_Plan_de_realisation_v2.docx": ("Plan de réalisation v2", "12 tâches en développement piloté par les tests"),
 "08_Budget.docx": ("Budget", "Budget 2027 de la petite équipe payée"),
 "09_Business_plan.docx": ("Business plan", "Revenus, coûts et besoin de financement sur trois ans"),
}

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)

def para(cell_or_doc, text="", size=11, bold=False, color=None, align=None, after=0, first=False):
    p = cell_or_doc.paragraphs[0] if first else cell_or_doc.add_paragraph()
    if text:
        r = p.add_run(text); r.font.size = Pt(size); r.bold = bold
        if color: r.font.color.rgb = RGBColor.from_string(color)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p

def page_field(paragraph):
    run = paragraph.add_run()
    for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        run._r.append(e)

def process(path, title, subtitle):
    d = Document(path)
    body = d.element.body
    # 1. retirer l'ancien bloc de titre (docs générés par build_docs.py)
    ps = d.paragraphs
    if ps and ps[0].text.strip() == "Deliver-A":
        for p in ps[:4]: p._element.getparent().remove(p._element)
    def lvl(p):
        n = p.style.name.lower()
        for k in (1, 2, 3):
            if n in ("heading %d" % k, "titre %d" % k): return k
        return 0
    heads = []
    for L in (1, 2, 3):
        heads = [p.text for p in d.paragraphs if 0 < lvl(p) <= L]
        if len(heads) >= 5: break
    first = body[0]
    new_elems = []
    # 2. construire la page de garde en fin de document puis la déplacer au début
    start = len(body) - (1 if body.find(qn("w:sectPr")) is not None else 0)
    band = d.add_table(rows=1, cols=1)
    c = band.cell(0, 0)
    c.width = Cm(16)
    shade(c, NUIT)
    para(c, first=True, after=40)
    p = para(c, after=0); p.paragraph_format.left_indent = Cm(0.8)
    if os.path.exists(LOGO): p.add_run().add_picture(LOGO, width=Cm(2.6))
    p = para(c, "Deliver-A", 16, True, "00E672", after=8); p.paragraph_format.left_indent = Cm(0.8)
    p = para(c, title, 30, True, "FFFFFF", after=6); p.paragraph_format.left_indent = Cm(0.8)
    p = para(c, subtitle, 14, False, "C9D1EA", after=40); p.paragraph_format.left_indent = Cm(0.8)
    para(d, "", after=30)
    meta = [("Version", "2.0"), ("Date", "22 décembre 2026"), ("Statut", "Document de travail à valider"),
            ("Projet", "Deliver-A, livraison à Douala (acheteur, vendeur, livreur, propriétaire)"),
            ("Sponsor / propriétaire", "À CONFIRMER"), ("Chef de projet", "À CONFIRMER"), ("Validation", "À CONFIRMER")]
    t = d.add_table(rows=len(meta), cols=2)
    names = [st.name for st in d.styles]
    for cand in ("Light Grid Accent 1", "Table Grid", "Table"):
        if cand in names: t.style = cand; break
    for i, (k, v) in enumerate(meta):
        t.cell(i, 0).text = k; t.cell(i, 1).text = v
        for r in t.cell(i, 0).paragraphs[0].runs: r.bold = True
        t.cell(i, 0).width = Cm(5); t.cell(i, 1).width = Cm(11)
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    # 3. sommaire (liste des titres, sans numéros de page)
    para(d, "Sommaire", 20, True, NUIT, after=10)
    for h in heads: para(d, h, 11, after=4)
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    moved = list(body)[start:]
    sect = body.find(qn("w:sectPr"))
    for e in moved:
        if e is sect: continue
        body.remove(e); first.addprevious(e)
    # 4. numéros de page, pas sur la page de garde
    s = d.sections[0]
    s.different_first_page_header_footer = True
    fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Deliver-A — " + title + " — page "); r.font.size = Pt(9)
    page_field(fp)
    d.save(path)

if __name__ == "__main__":
    for f, (t, s_) in DOCS.items():
        if os.path.exists(f): process(f, t, s_); print("couverture", f)
