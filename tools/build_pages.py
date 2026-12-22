"""Generate the three static pages. Run python3 tools/build_pages.py."""
import re
from html import escape
from pathlib import Path
from studies import STUDIES

ROOT = Path(__file__).resolve().parents[1]
EMAIL = "f.m.martins@tudelft.nl"
GH = "https://github.com/EngFlavioMartins/"
STYLE = "/assets/styles.css?v=20261222-art"
PROFILES = [("GitHub", "https://github.com/EngFlavioMartins"),
            ("Google Scholar", "https://scholar.google.com/citations?user=WZXamCcAAAAJ&hl=en"),
            ("ORCID", "https://orcid.org/0000-0002-1374-5760"),
            ("LinkedIn", "https://www.linkedin.com/in/flavio-martins-8bb89772")]
PAINTING = ('Nicola Facchinetti, <i>Lagoa Rodrigo de Freitas, Rio de Janeiro</i>, c. 1884 · public domain, '
            '<a href="https://commons.wikimedia.org/wiki/File:Nicola_Facchinetti_-_Lagoa_Rodrigo_de_Freitas,_Rio_de_Janeiro,_ca._1884.jpg" '
            'rel="noreferrer">Wikimedia Commons</a>')


def a(text, url):
    rel = "" if url.startswith(("/", "mailto:")) else ' rel="noreferrer"'
    return f'<a href="{escape(url)}"{rel}>{text}</a>'


# ---------------------------------------------------------------- shared header and footer
def site_header(current, intro=""):
    here = ' aria-current="page"'
    nav = "".join(f'<a href="{href}"{here if key == current else ""}>{label}</a>'
                  for key, href, label in [("home", "/", "Research"), ("publications", "/publications/", "Publications"), ("cv", "/cv/", "CV")])
    return f"""    <!-- site:header -->
    <div class="hero-band {current}">
      <picture class="panorama">
        <source media="(max-width: 640px)" srcset="/assets/hero/facchinetti-lagoa-1200.webp">
        <img src="/assets/hero/facchinetti-lagoa-2400.webp" width="2400" height="777" fetchpriority="high"
             alt="Lagoa Rodrigo de Freitas in Rio de Janeiro at sunset, painted by Nicola Facchinetti">
      </picture>
      <header class="site-header shell">
        <a class="wordmark" href="/" aria-label="Flavio Martins, home"><img src="/assets/logo.svg" width="42" height="42" alt="FM"><span>Flavio Martins</span></a>
        <nav class="site-nav" aria-label="Primary navigation">{nav}</nav>
      </header>
{intro}      <div class="shell art-credit">
        <a href="/assets/hero/facchinetti-lagoa-2400.webp" aria-label="View the full painting by Nicola Facchinetti">
          <i>Lagoa Rodrigo de Freitas</i>, c. 1884 <span aria-hidden="true">↗</span>
        </a>
      </div>
    </div>
    <!-- /site:header -->"""


def page_intro(title, lede, actions):
    def attrs(u):
        return " download" if u.endswith(".pdf") else (' rel="noreferrer"' if u.startswith("http") else "")
    buttons = "".join(f'<a class="button {"button-primary" if i == 0 else "button-ghost"}" href="{escape(u)}"{attrs(u)}>{t}</a>'
                      for i, (t, u) in enumerate(actions))
    return f"""      <section class="page-intro shell">
        <div>
          <h1>{title}</h1>
          <p class="page-lede">{lede}</p>
        </div>
        <div class="page-actions">{buttons}</div>
      </section>
"""


def site_footer():
    links = "".join(f"<li>{a(t, u)}</li>" for t, u in PROFILES)
    return f"""<!-- site:footer -->
    <footer class="site-footer">
      <div class="shell footer-inner">
        <div class="footer-id">
          <img src="/assets/logo.svg" width="36" height="36" alt="FM logo" />
          <div><p class="footer-name">Flavio A. C. Martins</p><p>PhD candidate · Wind Energy, TU Delft</p></div>
        </div>
        <ul class="footer-links" role="list">{links}<li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul>
      </div>
      <p class="shell footer-credit">{PAINTING}</p>
    </footer>
    <!-- /site:footer -->"""


def head(title, description, extra=""):
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="description" content="{description}" />
    <meta name="theme-color" content="#191d19" />
    <title>{title}</title>
    <link rel="icon" type="image/svg+xml" href="/assets/logo.svg" />
    <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png" />
    <link rel="apple-touch-icon" href="/assets/logo-180.png" />
    <link rel="stylesheet" href="{STYLE}" />
    <script src="/assets/site.js?v=20261222" defer></script>{extra}
  </head>
  <body>
    <a class="skip-link" href="#main">Skip to content</a>
"""


# ---------------------------------------------------------------- publications
TYPES = [("journal", "Journal articles"), ("preprint", "Preprints"),
         ("conference", "Conference papers and talks"), ("report", "Technical and academic reports")]
PUBLICATIONS = [
    dict(type="journal", year=2026, title="OpenONDA: A Python Interface for In-Line Control of OpenFOAM Solvers",
         authors="Flavio A. C. Martins, Alexander van Zuijlen, Carlos S. Ferreira", venue="OpenFOAM Journal, 6, 187–206", doi="10.51560/ofj.v6.151", code=GH + "OpenONDA"),
    dict(type="journal", year=2025, title="Proof of Concept for Multirotor Systems with Vortex-Generating Modes for Regenerative Wind Energy: A Study Based on Numerical Simulations and Experimental Data",
         authors="Flavio A. C. Martins, A. van Zuijlen, C. S. Ferreira", venue="Wind Energy Science, 10, 41–58", doi="10.5194/wes-10-41-2025",
         code=GH + "openfoam-actuator-surface"),
    dict(type="journal", year=2021, title="Detection of Vortical Structures in Sparse Lagrangian Data Using Coherent-Structure Colouring",
         authors="Flavio A. C. Martins, A. Sciacchitano, D. E. Rival", venue="Experiments in Fluids, 62(4), 69", doi="10.1007/s00348-021-03135-5",
         code=GH + "coherent-structure-colouring"),
    dict(type="journal", year=2019, title="A Linear Approach for Sizing Optimization of Isostatic Trussed Structures Subjected to External and Self-Weight Loads",
         authors="Flavio A. C. Martins, J. P. J. Avila, M. A. da Silva", venue="International Journal of Steel Structures, 19(4), 1146–1157",
         doi="10.1007/s13296-018-0194-8", code=GH + "truss-sizing-optimisation"),
    dict(type="journal", year=2019, title="Effects of the Reynolds Number and Structural Damping on Vortex-Induced Vibrations of an Elastically-Mounted Rigid Cylinder",
         authors="Flavio A. C. Martins, J. P. J. Avila", venue="International Journal of Mechanical Sciences, 156, 235–249",
         doi="10.1016/j.ijmecsci.2019.03.024", code=GH + "vortex-induced-vibration"),
    dict(type="journal", year=2019, title="Three-Dimensional CFD Analysis of Damping Effects on Vortex-Induced Vibrations of 2DOF Elastically-Mounted Circular Cylinders",
         authors="Flavio A. C. Martins, J. P. J. Avila", venue="Marine Structures, 65, 12–31", doi="10.1016/j.marstruc.2019.01.005",
         code=GH + "vortex-induced-vibration"),
    dict(type="journal", year=2018, title="Mecânica Celeste e a Teoria dos Sistemas Dinâmicos: Uma Revisão do Problema Circular Restrito de Três Corpos",
         authors="Flavio A. C. Martins, M. Zanotello", venue="Revista Brasileira de Ensino de Física, 40(2), e2310",
         doi="10.1590/1806-9126-rbef-2017-0174", code=GH + "celestial-dynamics"),
    dict(type="preprint", year=2026, title="Toward Meshless Turbulent Flow Simulation: LES-Integrated Vortex Particle Method",
         authors="Flavio A. C. Martins, A. van Zuijlen, C. S. Ferreira", venue="arXiv:2601.06942", url="https://arxiv.org/abs/2601.06942"),
    dict(type="preprint", year=2021, title="A Voronoi-Tessellation-Based Approach for Detection of Coherent Structures in Sparsely-Seeded Flows",
         authors="Flavio A. C. Martins, D. E. Rival", venue="arXiv:2103.09884", url="https://arxiv.org/abs/2103.09884",
         code=GH + "voronoi-coherent-structures"),
    dict(type="conference", year=2026, title="Toward a 3D Hybrid Vortex Particle–Grid Approach for External Flows",
         authors="Flavio A. C. Martins, A. van Zuijlen, D. A. von Terzi", venue="Journal of Physics: Conference Series, 3224(4), 042069",
         doi="10.1088/1742-6596/3224/4/042069"),
    dict(type="conference", year=2024, title="Numerical Investigation of Atmospheric Boundary Layer Control in Wind Farms with Multirotor Systems",
         authors="Flavio A. C. Martins, C. S. Ferreira, A. van Zuijlen", venue="Journal of Physics: Conference Series, 2767(7), 072006",
         doi="10.1088/1742-6596/2767/7/072006"),
    dict(type="conference", year=2024, title="Enhancing Wind Farm Efficiency Through Active Control of the Atmospheric Boundary Layer’s Vertical Entrainment of Momentum",
         authors="C. S. Ferreira, D. Bensason, T. J. Broertjes, A. Sciacchitano, Flavio A. C. Martins, A. G. Ajay",
         venue="Journal of Physics: Conference Series, 2767(9), 092107", doi="10.1088/1742-6596/2767/9/092107"),
    dict(type="conference", year=2022, title="State-Observer-Based Data Assimilation for Real Flow Analysis: Integrating Computation and Measurement",
         authors="Flavio A. C. Martins, A. Alcântara, D. E. Rival", venue="NATO Unclassified technical meeting, Kingston, Canada"),
    dict(type="conference", year=2018, title="Three-Dimensional CFD Analysis of Damping Effects on Vortex-Induced Vibrations of 2DOF Cylinders",
         authors="Flavio A. C. Martins, J. P. J. Avila", venue="SIIC-USP, São Paulo, Brazil",
         url="https://uspdigital.usp.br/siicusp/siicPublicacao.jsp?codmnu=7210"),
    dict(type="conference", year=2018, title="Detection of Damage in Aerospace Structures Using Optimization Techniques on Impact Tests Results",
         authors="Flavio A. C. Martins, M. A. da Silva, R. M. L. R. F. Brasil",
         venue="Proceeding Series of the Brazilian Society of Computational and Applied Mathematics (CNMAC)",
         url="https://proceedings.sbmac.org.br/sbmac/article/download/1878/1896"),
    dict(type="conference", year=2017, title="Topology Optimization of 2D Trussed Structures", authors="Flavio A. C. Martins, M. A. da Silva, R. M. L. R. F. Brasil",
         venue="CILAMCE, São José dos Campos, Brazil", doi="10.20906/cps/cilamce2017-0035"),
    dict(type="conference", year=2017, title="Analysis of the Dynamic Response of the Internal Structure of the ONERA M6 Wing",
         authors="Flavio A. C. Martins, M. A. da Silva", venue="IX Workshop in Dynamic Systems, São Paulo, Brazil"),
    dict(type="conference", year=2017, title="Identification of Damage in Aerospace Structures Using Optimization Techniques and Impact Tests",
         authors="Flavio A. C. Martins, M. A. da Silva", venue="ASCE Engineering Mechanics Institute Conference, Rio de Janeiro, Brazil"),
    dict(type="report", year=2022, title="Calibration of Menter’s RANS γ-Model for Transonic, Transitional Flows",
         authors="Flavio A. C. Martins et al.", venue="RivalLab / Pratt & Whitney Canada (NDA-protected)"),
    dict(type="report", year=2018, title="Optimization of the Internal Structure of Statically and Dynamically Loaded Wings",
         authors="Flavio A. C. Martins, M. A. da Silva", venue="UFABC research report (CNPq-funded)",
         url="https://propes.ufabc.edu.br/simposios/index.php?conference=EIC&schedConf=8EIC2018&page=paper&op=view&path%5B%5D=3344"),
    dict(type="report", year=2017, title="Applications of Dynamical Systems Theory to Biological and Chemical Problems",
         authors="Flavio A. C. Martins, M. Zanotello", venue="UFABC research report (CNPq-funded)",
         url="https://propes.ufabc.edu.br/simposios/index.php?conference=EIC&schedConf=7EIC2017&page=paper&op=view&path%5B%5D=2966"),
    dict(type="report", year=2016, title="Celestial Mechanics and the Theory of Dynamic Systems: A Revision of the Circular Restricted Three-Body Problem",
         authors="Flavio A. C. Martins, M. Zanotello", venue="UFABC research report (CNPq-funded)",
         url="https://propes.ufabc.edu.br/simposios/index.php?conference=EIC&schedConf=6EIC2016&page=paper&op=view&path%5B%5D=2502"),
]


def authors_html(text):
    return re.sub(r"(Flavio A\. C\. Martins)", r"<strong>\1</strong>", escape(text))


def publication(p):
    url = p.get("url") or (f"https://doi.org/{p['doi']}" if p.get("doi") else None)
    title = a(escape(p["title"]), url) if url else escape(p["title"])
    meta = escape(p["venue"]) + (f" · DOI {p['doi']}" if p.get("doi") else "")
    links = []
    if url:
        links.append(a("Paper ↗" if p["type"] != "report" else "Read ↗", url))
    if p.get("code"):
        links.append(a("Code ↗", p["code"]))
    return f"""          <li class="pub">
            <span class="year">{p["year"]}</span>
            <div class="pub-body">
              <h3>{title}</h3>
              <p class="pub-authors">{authors_html(p["authors"])}</p>
              <p class="pub-meta">{meta}</p>
              {'<p class="pub-links">' + "".join(links) + "</p>" if links else ""}
            </div>
          </li>
"""


def publications_page():
    groups = []
    chips = []
    for key, name in TYPES:
        items = sorted((p for p in PUBLICATIONS if p["type"] == key), key=lambda p: -p["year"])
        chips.append(f'<a href="#{key}">{name} <span>{len(items)}</span></a>')
        groups.append(f"""      <section class="pub-group" id="{key}" aria-labelledby="{key}-heading">
        <h2 id="{key}-heading">{name} <span>{len(items)}</span></h2>
        <ol class="pub-list" role="list">
{"".join(publication(p) for p in items)}        </ol>
      </section>
""")
    intro = page_intro("Publications", "Journal articles, preprints, conference contributions and technical reports.",
                       [("Google Scholar ↗", PROFILES[1][1]), ("ORCID ↗", PROFILES[2][1])])
    return (head("Publications · Flavio A. C. Martins",
                 "Journal articles, preprints, conference papers and reports by Flavio A. C. Martins.")
            + site_header("publications", intro) + f"""

    <main id="main" class="page-light">
      <nav class="pub-toc shell" aria-label="Publication types">{"".join(chips)}</nav>
      <div class="pub-shell shell">
{"".join(groups)}      </div>
    </main>

    {site_footer()}
  </body>
</html>
""")


# ---------------------------------------------------------------- CV
def item(date, title, place, lines=(), extra=""):
    bullets = "".join(f"<li>{x}</li>" for x in lines)
    return f"""              <article class="cv-item">
                <p class="cv-date">{date}</p>
                <div>
                  <h4>{title}</h4>
                  <p class="cv-place">{place}</p>{extra}
                  {f'<ul>{bullets}</ul>' if bullets else ''}
                </div>
              </article>
"""


def section(title, body, sid=None):
    return f"""            <section class="cv-section"{f' id="{sid}"' if sid else ''}>
              <h3>{title}</h3>
{body}            </section>
"""


LANG_SHORT = '              <p class="cv-plain">Portuguese (native) · English (C2) · Dutch (B1)</p>\n'
LANG_LONG = '              <p class="cv-plain">Portuguese (native) · English (fluent, C2) · Dutch (intermediate, B1)</p>\n'


def numbered(entries):
    return '              <ol class="cv-list">' + "".join(f"<li>{e}</li>" for e in entries) + "</ol>\n"


EDUCATION = [
    ("2023 – present", "PhD in Aerospace Engineering (in progress)", "TU Delft, Delft, the Netherlands",
     ["Thesis: 3D unsteady CFD model for multi-rotor body fluid–structure interaction.",
      "Promotor: Prof. Dr. ir. Carlos Simão Ferreira · Supervisor: Dr. Alexander van Zuijlen."]),
    ("2019 – 2021", "MASc in Mechanical &amp; Materials Engineering · GPA 4.2/4.3", "Queen’s University, Kingston, Canada",
     ["Thesis: Detecting Lagrangian coherent structures in realistic experimental fluid-flow data sets "
      "(" + a("read online", "https://qspace.library.queensu.ca/handle/1974/28695") + ").",
      "Supervisor: Dr. David E. Rival."]),
    ("2016 – 2018", "BSc in Aerospace Engineering (honours, valedictorian) · GPA 3.7/4.0", "Federal University of ABC (UFABC), Santo André, Brazil",
     ["Thesis: Vibration analysis and FSI effects of two-dimensional aeroelastic aeronautical structures.",
      "Supervisor: Dr. Marcelo S. Araujo."]),
    ("2012 – 2016", "BSc in Science &amp; Technology (honours) · GPA 3.6/4.0", "Federal University of ABC (UFABC), Santo André, Brazil", []),
]


def cv_page():
    # ---- professional (concise)
    prof_experience = "".join([
        item("2023 – present", "PhD candidate · computational aerodynamics", "TU Delft, Wind Energy section",
             ["Developed OpenONDA, a Python interface for stepwise control of OpenFOAM solvers, published in the OpenFOAM Journal (2026).",
              "Studied multirotor wakes and the transport of momentum in wind farms. Compared simulations with wind tunnel measurements.",
              "Co-supervised an MSc thesis (GPU fast multipole method); supervise BSc project teams."]),
        item("2021 – 2022", "Research engineer", "RivalLab, Queen’s University · project with Pratt &amp; Whitney Canada",
             ["Calibrated a transition-sensitive RANS model (k–ω–γ) against experiments for transonic turbine flows; delivered an NDA-protected report.",
              "Designed and built towing-tank rigs with actuation and instrumentation; acquired and processed PIV/PTV and force data."]),
        item("2019 – 2021", "Graduate researcher (MASc) · fluid dynamics", "Queen’s University, Kingston, Canada",
             ["Developed graph-based methods to detect coherent structures in sparse particle-tracking data; published in Experiments in Fluids (2021).",
              "Evaluated a marine propulsion and energy-harvesting concept with CFD, towing-tank tests and force measurements."]),
        item("2018 – 2019", "Research associate · fluid–structure interaction", "Federal University of ABC, Santo André, Brazil",
             ["Modelled vortex-induced vibration of elastically mounted cylinders in 2D and 3D CFD, quantifying the effects of damping and Reynolds number; published in Marine Structures and the International Journal of Mechanical Sciences (2019)."]),
        item("2017 – 2018", "Mechanical engineering intern", "Civil Structural Engineering Ltd, São Paulo, Brazil",
             ["Supported civil and steel-structure projects: site visits, load estimation, CAD drawings, reports and client presentations.",
              "Developed a real-time data-acquisition system for vibration monitoring of machine foundations, with sensors and spectral analysis."]),
    ])
    skills = [("Programming", "Python · C++ · CUDA · MATLAB · Git · Linux · GPU computing"),
              ("CFD and numerical methods", "OpenFOAM · RANS · LES · finite-volume and vortex-particle methods · mesh generation · FSI"),
              ("Structures", "FEM/FEA · Abaqus · ANSYS · structural dynamics · SolidWorks · load estimation · optimisation"),
              ("Experiments and data", "PIV/PTV · data acquisition · wind tunnels and towing tanks · force and pressure measurements · signal and statistical analysis · model calibration · data assimilation")]
    skill_html = '              <dl class="cv-skills">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in skills) + "</dl>\n"
    prof_education = "".join(item(d, t, p) for d, t, p, _ in EDUCATION)
    prof_side = "".join([
        section("Leadership and community", numbered([
            "<strong>Chair, Aerospace Engineering PhD Council</strong>, TU Delft (2025–2026; member since 2023): redesigned the annual PhD symposium (nearly 200 attendees), cut its budget from EUR 20,000 to 5,000 and secured industry sponsorship.",
            "<strong>Member, University PhD Council</strong>, TU Delft (2026): university-wide events, budgets and stakeholder coordination.",
            "<strong>TU Delft representative, Dutch OpenFOAM user community</strong> (2023–2026): co-organised the national user meetings."])),
        section("Teaching and outreach", numbered([
            "Teaching assistant, experimental fluid-dynamics labs, Queen’s University (2019–2021); MATLAB and Abaqus workshops (2017–2018).",
            "OffshoreWind4Kids team leader (2024–2026); developed Wind for Kids teaching materials for primary schools (2024–2025)."])),
        section("Languages", LANG_SHORT),
    ])
    professional = f"""        <article id="panel-professional" class="cv-panel" role="tabpanel" aria-labelledby="tab-professional" data-cv-panel="professional">
          <h2 class="sr">Professional CV</h2>
          <p class="cv-summary">I develop simulation software for wind energy, marine and aerospace applications. My work over more than seven years includes building GPU solvers in Python, C++ and CUDA, writing Python interfaces to OpenFOAM and testing models against experiments.</p>
          <div class="cv-columns">
            <div>
{section("Experience", prof_experience)}{section("Education", prof_education)}            </div>
            <div>
{section("Technical skills", skill_html)}{prof_side}            </div>
          </div>
        </article>
"""
    # ---- academic (extensive)
    research = "".join([
        item("2023 – present", "PhD candidate", "TU Delft Wind Energy Institute · supervisors Prof. Dr. ir. C. Simão Ferreira and Dr. A. van Zuijlen",
             ["Compared numerical predictions of multirotor wakes with wind tunnel measurements.",
              "Investigated vortex-generating multirotor configurations for regenerative wind energy and their effect on atmospheric-boundary-layer entrainment in wind farms.",
              "Wrote a GPU-based particle solver with an integrated LES methodology for meshless turbulent-flow simulation of external flows."]),
        item("2019 – 2022", "MASc student and research engineer", "Queen’s University, Kingston, Canada · supervisor Dr. David E. Rival",
             ["Developed a graph-theory-based technique for detecting coherent motion in tracer data.",
              "Designed and benchmarked a hybrid propulsion and energy-harvesting system for marine applications using CFD.",
              "Ran towing-tank experiments on unsteady airfoil and delta-wing flows, collecting and analysing PIV, PTV and force data at high Reynolds numbers."]),
        item("2018 – 2019", "Research associate", "UFABC Fluid–Structure Interaction Lab, Santo André, Brazil · supervisor Dr. Juan Avila",
             ["Conducted 2D and 3D CFD studies of vortex-induced vibration of elastically mounted cylinders, with relevance to offshore riser dynamics.",
              "Investigated the influence of mechanical parameters and damping on the cylinder’s vibration response."]),
        item("2016 – 2018", "Undergraduate research fellow (CNPq)", "UFABC, Santo André, Brazil · supervisor Dr. Marcelo S. Araujo",
             ["Optimised the internal structure of statically and dynamically loaded wings."]),
        item("2015 – 2017", "Undergraduate research fellow (CNPq)", "UFABC, Santo André, Brazil · supervisor Prof. Dr. Marcelo Zanotello",
             ["Studied celestial mechanics through the circular restricted three-body problem.",
              "Applied dynamical-systems theory to biological and chemical problems."]),
    ])
    professional_exp = "".join([
        item("2021 – 2022", "Research engineer", "RivalLab, partnership with Pratt &amp; Whitney Canada, Kingston, Canada",
             ["Calibrated a transitional RANS turbulence model (k–ω–γ) against experimental data to improve aircraft-turbine simulations.",
              "Designed and built towing-tank set-ups for aerodynamic surface analysis, integrating actuation and measurement systems.",
              "Acquired and post-processed PIV and PTV data to characterise unsteady surface-flow fields."]),
        item("2017 – 2018", "Mechanical engineering intern", "Civil Structural Engineering Ltd, São Paulo, Brazil · manager Dr. Marcelo Araujo",
             ["Contributed to civil-engineering projects from client site visits and load estimation to structural modelling and reporting.",
              "Developed a real-time data-acquisition and spectral-analysis system for vibration measurements in machine foundations."]),
    ])
    academic_education = "".join(item(d, t, p, lines) for d, t, p, lines in EDUCATION)
    counts = {k: sum(p["type"] == k for p in PUBLICATIONS) for k, _ in TYPES}
    pubs_by_type = ""
    for key, name in TYPES:
        entries = [f'{authors_html(p["authors"])} ({p["year"]}). {a(escape(p["title"]), p.get("url") or ("https://doi.org/" + p["doi"] if p.get("doi") else "#")) if (p.get("url") or p.get("doi")) else escape(p["title"])}. <i>{escape(p["venue"])}</i>.'
                   for p in sorted((p for p in PUBLICATIONS if p["type"] == key), key=lambda p: -p["year"])]
        pubs_by_type += f'              <h4 class="cv-subhead">{name} ({counts[key]})</h4>' + "\n" + numbered(entries)
    teaching = "".join([
        item("2025 – 2026", "Project supervisor · Test, Analysis and Simulation", "TU Delft",
             ["Used student-led explanations and technical questioning to assess understanding of project methods, assumptions and results."]),
        item("2026", "MSc thesis co-supervisor", "TU Delft · with Dr. Alexander van Zuijlen",
             ["GPU-accelerated Cartesian fast multipole method for particle-based flow simulation (" +
              a("read online", "https://repository.tudelft.nl/record/uuid:f9db5fcd-e277-4e11-9b27-a3f2d2b2dc44") + ")."]),
        item("2019 – 2021", "Teaching assistant · experimental fluid dynamics", "Queen’s University, Kingston, Canada",
             ["Taught undergraduate laboratory sessions and supported courses on experimental fluid dynamics."]),
        item("2017 – 2018", "Lecturer, Workshop in Mechanical Engineering (WEM)", "UFABC, São Paulo, Brazil",
             ["Implementation of finite-element codes in MATLAB (2018).",
              "Introduction to structural analysis with the finite-element software Abaqus (2017 and 2018)."]),
    ])
    academic = f"""        <article id="panel-academic" class="cv-panel" role="tabpanel" aria-labelledby="tab-academic" data-cv-panel="academic" hidden>
          <h2 class="sr">Academic CV</h2>
          <p class="cv-summary">I study unsteady flows, turbulence and fluid–structure interaction, combining numerical methods with experimental flow measurements. My work spans wind-energy wakes, marine dynamics and coherent structures in particle-tracking data.</p>
          <div class="cv-single">
{section("Education", academic_education)}{section("Research experience", research)}{section("Professional experience", professional_exp)}{section("Open-source software", item("2023 – present", "OpenONDA · Python interface to OpenFOAM", a("github.com/EngFlavioMartins/OpenONDA", GH + "OpenONDA"), ["Control OpenFOAM from Python and exchange data with other scientific tools at each time step."]) + item("2018 – 2026", "Research codes", a("github.com/EngFlavioMartins", PROFILES[0][1]), ["Open repositories for wake actuators in OpenFOAM, coherent-structure detection, vortex-induced vibration, truss sizing, three-body dynamics, lifting-line and vortex-panel solvers. See the " + a("homepage", "/") + "."]))}{section("Publications", pubs_by_type, "publications")}{section("Teaching and supervision", teaching)}{section("Honours and awards", numbered(["Institute of Engineering Award (2018), for ranking among the top three graduates of UFABC’s aerospace engineering programme.", "Second-highest GPA in the history of UFABC’s aerospace engineering programme, as of 2018."]))}{section("Academic leadership and service", numbered([
        "<strong>Chair, Aerospace Engineering PhD Council</strong>, TU Delft (member 2023–2024; chair 2025–2026). Redesigned the annual PhD symposium as a talk-show-format event with expert panels (nearly 200 attendees) while cutting its budget by about 75% (EUR 20k to 5k); secured industry funding for internal events; introduced council-rotation rules and PhD office hours.",
        "<strong>Member, TU Delft University PhD Council</strong> (2026). Designed and delivered university-wide events connecting PhD candidates across faculties: budgets, schedules, stakeholder coordination and fundraising.",
        "<strong>TU Delft representative, Dutch OpenFOAM User Community</strong> (2023–2026). Co-organised the national user meetings, curating tutorial content and recruiting speakers.",
        "<strong>Student journalist, DUWIND</strong>, WindEurope Annual Event 2025 (Copenhagen). Produced a specialist interview series (12 interviews, 4 reports) and joined a panel with a policymaker on engineering education and a unified European engineering CV.",
        "<strong>Q&amp;A volunteer, TU Delft Start-up Module A</strong> (2023). Supported incoming PhD candidates across nine editions of the course."]))}{section("Outreach and public engagement", numbered([
        "Volunteer instructor (2023) and team leader (2024–2026), " + a("OffshoreWind4Kids", "https://www.offshorewind4kids.com/") + ": wind-energy beach demonstrations with model turbines for children and parents.",
        "Educational materials developer, Wind for Kids (2024–2025): booklets, games and classroom activities for primary-school teachers, refined through trials with schoolchildren.",
        "Faculty open-day volunteer, TU Delft (2023–2025), for the Wind Energy section.",
        "Instructor volunteer, 015 Duurzaam programme, Delft public library (2023): water management and wind energy for children.",
        "Volunteer lecturer, UFABC VII Workshop on Mechanical and Marine Engineering (2018): mini-courses on finite-element structural analysis."]))}{section("Media and public visibility", numbered([
        "Panellist at three TU Delft events: the " + a("Safety Beyond Boundaries", "https://www.tudelft.nl/en/events/2024/lr/tu-delft-ae-diversity-inclusion-safety-beyond-boundaries-panel") + " D&amp;I panel on aerospace and LGBTIQ+ safety (2024), the AE D&amp;I Week panel representing visible minorities (2024), and TU Delft for Life, on the PhD as a career path.",
        "Interview in TU Delft Aerospace Engineering news on the Triangle Tuning programme (2024).",
        "Academic profile featured in the Institute of Engineering yearly magazine (2019)."]))}{section("Languages", LANG_LONG)}          </div>
        </article>
"""
    intro = page_intro("Curriculum vitae", "Choose the two-page professional summary or the full academic record.",
                       [("Professional PDF ↓", "/downloads/flavio-martins-professional-cv.pdf"),
                        ("Academic PDF ↓", "/downloads/flavio-martins-academic-cv.pdf")])
    return (head("CV · Flavio A. C. Martins",
                 "Professional and academic CV of Flavio A. C. Martins: CFD, fluid–structure interaction, wind energy and scientific software.",
                 '\n    <script src="/assets/cv-tabs.js?v=20261222" defer></script>\n    <noscript><style>.cv-panel[hidden]{display:block}.cv-tabs{display:none}</style></noscript>')
            + site_header("cv", intro) + f"""

    <main id="main" class="page-light">
      <section class="cv-shell shell">
        <div class="cv-tabs" role="tablist" aria-label="CV version">
          <button id="tab-professional" role="tab" aria-selected="true" aria-controls="panel-professional" data-cv-tab="professional">Professional</button>
          <button id="tab-academic" role="tab" aria-selected="false" aria-controls="panel-academic" data-cv-tab="academic" tabindex="-1">Academic</button>
        </div>
{professional}{academic}      </section>
    </main>

    {site_footer()}
  </body>
</html>
""")



# ---------------------------------------------------------------- research
def annotations(d):
    if not d["axis"]:
        return ""
    ticks = "".join(f'<span class="tick" style="left:{x}%;top:{y}%">{value}</span>'
                    for x, y, value in d["axis"])
    unit = "R" if d["name"] == "rotor" else "D"
    x, y, _ = d["axis"][len(d["axis"]) // 2]
    if len(d["axis"]) % 2 == 0:
        x0, y0, _ = d["axis"][1]
        x, y = (x0 + x) / 2, (y0 + y) / 2
    arrow = "" if d["name"] == "scan" else '<span class="wind"><i>U</i><sub>∞</sub></span>'
    return f'{ticks}<i class="axis" style="left:{x}%;top:{y}%">x/{unit}</i>{arrow}'


def study(d, n):
    name, slug = d["name"], d["slug"]
    path = "/assets/figures/" + name
    links = []
    for i, paper in enumerate(d["papers"]):
        label = "Preprint" if paper.startswith("https") else "Paper"
        if len(d["papers"]) > 1:
            label = ["Mechanical Sciences", "Marine Structures"][i]
        links.append(a(label + " ↗", paper if paper.startswith("https") else "https://doi.org/" + paper))
    links.append(a("Code ↗", GH + d["repo"]))
    alias = '<span id="openfoam-actuator-surface"></span>' if name == "wing" else ""
    ramp = "blue" if name in ("wing", "scan", "orbit") else "signed"
    scale = "".join(f"<span>{t}</span>" for t in d["ticks"])
    return f"""
        <article class="study {name}" id="{slug}" aria-labelledby="title-{name}">
          {alias}<header class="study-title">
            <div><p class="field">{d["field"]}</p><h3 id="title-{name}">{d["title"]}</h3></div>
            <div class="pager" hidden>
              <button type="button" data-step="-1" aria-label="Previous study">←</button>
              <span>{n:02} / {len(STUDIES)}</span>
              <button type="button" data-step="1" aria-label="Next study">→</button>
            </div>
          </header>
          <figure>
            <div class="player">
              <div class="frame"><div class="frame-inner">
                <video width="1280" height="600" controls playsinline muted preload="none"
                       aria-label="{d['title']}, silent animation" aria-describedby="caption-{name}"
                       {"" if n == 1 else "data-"}poster="{path}.png">
                  <source src="{path}.mp4" type="video/mp4">
                  <source src="{path}.webm" type="video/webm">
                  {a("Download video", path + ".mp4")}
                </video>
                {annotations(d)}</div>
              </div>
              <div class="legend">
                <span class="condition">{d["context"]}</span>
                <span>{d["metric"]} <i>{d["formula"]}</i></span>
                <span class="scale {ramp}">{scale}</span>
              </div>
              <div class="controls" hidden>
                <button class="play" type="button">Play</button>
                <input type="range" min="0" max="100" step="0.1" value="0" aria-label="Seek in animation">
                <output aria-live="off">0:00</output>
                <button class="zoom" type="button" aria-expanded="false">Enlarge</button>
              </div>
              <p class="error" hidden>Playback unavailable. {a('Open the MP4', path + '.mp4')}.</p>
            </div>
            <figcaption id="caption-{name}">{escape(d["caption"])}</figcaption>
          </figure>
          <p class="finding">{escape(d["finding"])}</p>
          <details><summary>Model and visualisation</summary><p>{escape(d["note"])}</p></details>
          <div class="refs">{"".join(links)}<a class="permalink" href="#{slug}" aria-label="Link to {d['title']}">Figure link</a></div>
        </article>"""


def home_page():
    menu = "".join(f'<a href="#{d["slug"]}"><span>{i:02}</span>{d["title"]}</a>'
                   for i, d in enumerate(STUDIES, 1))
    select = "".join(f'<option value="{d["slug"]}">{i:02}  {d["title"]}</option>'
                     for i, d in enumerate(STUDIES, 1))
    studies = "".join(study(d, i) for i, d in enumerate(STUDIES, 1))
    intro = f"""
      <section class="intro shell" aria-labelledby="name">
        <h1 id="name">Flavio A. C. Martins</h1>
        <p class="role">PhD candidate in aerospace engineering at TU&nbsp;Delft</p>
        <p class="bio">I study the wakes behind wind turbines. I build open-source software to simulate the flow and compare it with wind tunnel measurements.</p>
        <div class="profiles">{a("Email", "mailto:" + EMAIL)}{a("Google Scholar", PROFILES[1][1])}{a("GitHub", PROFILES[0][1])}{a("ORCID", PROFILES[2][1])}{a("LinkedIn", PROFILES[3][1])}</div>
        <img src="/assets/flavio-martins.jpg" alt="Flavio Martins in front of a research aircraft" width="180" height="180">
      </section>
"""
    return (head("Flavio A. C. Martins · Computational aerodynamics",
                 "Wind turbine wakes, experimental fluid dynamics and scientific software. Research by Flavio A. C. Martins at TU Delft.")
            + site_header("home", intro) + f"""
    <noscript><style>
      {" ".join(".%s video {background: white url(/assets/figures/%s.png) center/contain no-repeat}" % (d["name"], d["name"]) for d in STUDIES)}
    </style></noscript>
    <main id="main" class="shell">
      <section class="gallery" aria-labelledby="work-heading">
        <div class="contents">
          <h2 id="work-heading">Research in motion</h2>
          <nav aria-label="Figures">{menu}</nav>
          <select aria-label="Choose a study" hidden>{select}</select>
        </div>
        <div class="studies">
          <p class="sr" role="status"></p>{studies}
        </div>
      </section>
      <article id="work-openonda" class="software">
        <h2>Open-source software</h2>
        <div><h3>OpenONDA</h3>
          <p>I developed a Python interface that lets researchers advance an OpenFOAM simulation one time step at a time and exchange data with other scientific tools.</p>
          <div class="refs">{a("OpenFOAM Journal ↗", "https://doi.org/10.51560/ofj.v6.151")}{a("Code ↗", GH + "OpenONDA")}</div>
        </div>
      </article>
    </main>
    {site_footer()}
  </body>
</html>
""")


if __name__ == "__main__":
    for directory, render in (("", home_page), ("cv", cv_page), ("publications", publications_page)):
        folder = ROOT / directory
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(render(), encoding="utf-8")
