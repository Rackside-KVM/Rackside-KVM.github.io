#!/usr/bin/env python3
"""Writes index.html (English) and pt/index.html (Portuguese) from one template.

The pages are plain files that GitHub Pages serves as they are; run this after changing the text and
commit what it writes. The design is the "Website: landing page" board of the Rackside OS canvas.
"""
from html import escape
from pathlib import Path

# The project's name and addresses live here only.
BRAND = {
    "name": "Rackside OS",
    "site": "https://rackside-kvm.github.io/",
    "repo": "https://github.com/Rackside-KVM/Rackside-RM10",
}
REPO = BRAND["repo"]

T = {
    "en": {
        "html_lang": "en",
        "title": f"{BRAND['name']}: open firmware for the GL.iNet Comet Pro",
        "desc": "Replace the factory software of the GL.iNet Comet Pro (RM10) KVM with an open system built on PiKVM. No cloud, safe updates, always reversible.",
        "skip": "Skip to content", "nav_label": "Sections", "lang_label": "Language",
        "nav": [("what", "What it is"), ("features", "Features"), ("install", "Install"), ("faq", "Questions")],
        "tape": "OPEN FIRMWARE · GL.iNet COMET PRO (RM10)",
        "h1": "Your KVM. Your rack. No cloud.",
        "lead": f"{BRAND['name']} replaces the factory software of the GL.iNet Comet Pro. You get the full PiKVM in your browser, a front screen that helps, and updates that cannot leave you stranded. The device never talks to a vendor cloud.",
        "cta_install": "How to install", "cta_source": "Source on GitHub",
        "status_head": "In development.",
        "status": "It runs every day on a test unit. Try it if you are comfortable flashing firmware; going back to the original is always possible.",
        "front_alt": "The device's front screen: the time, Wi-Fi, temperature, the address and the HDMI input.",
        "caption": "The front screen, as the device draws it",
        "what_lbl": "What it is", "what_h": "A keyboard, screen and mouse for a computer that is somewhere else",
        "what_p": "A KVM over IP plugs into a computer like a monitor and a keyboard would, and lets you use that computer from a browser. It works before the operating system starts, so you can fix a server that does not boot, change BIOS settings or install a new system without walking to the rack.",
        "how": [
            ("Plug it in", "HDMI and USB from the device to the computer you want to reach, and a network cable or Wi-Fi."),
            ("Open its address", "The front screen shows the address. Open it in any browser on your network."),
            ("Use the computer", "See its screen and type and click as if you were there, from power-on to desktop."),
        ],
        "feat_lbl": "Features", "feat_h": "What changes when you switch",
        "feats": [
            ("PRIVACY", "No cloud, no phone-home", "No vendor account, remote tunnel or background check-ins. The device talks only to what you point it at."),
            ("REMOTE CONTROL", "The full PiKVM in your browser", "Video up to 4K at 30 frames per second, keyboard, mouse and virtual USB drives, from the open-source PiKVM project."),
            ("FRONT SCREEN", "A front screen that helps", "Clock, network status, Wi-Fi setup on the screen or from your phone, and the HDMI input with a live preview. In English and Portuguese."),
            ("UPDATES", "Updates that cannot strand you", "The device keeps two copies of the system. A new version starts once as a trial and stays only if it works; if not, the device goes back by itself."),
            ("TRUST", "Signed, never locked", "Every release is signed. The device tells you whether a file is signed by the project, and still lets you install your own after a warning."),
            ("YOUR DEVICE", "Always reversible", "The factory recovery mode is never touched, so the original GL.iNet firmware goes back the same way it came off."),
        ],
        "inst_lbl": "Install", "inst_h": "Install in about five minutes",
        "inst_p": "You need the device, a computer with a network port (or a USB network adapter), a cable and a pin for the reset hole. These are GL.iNet’s own recovery steps, with our file instead of theirs.",
        "inst_dl": "Download the install file", "inst_guide": "Full guide",
        "inst_back": "Changed your mind? The same steps with GL.iNet’s firmware file put the original back.",
        "steps": [
            ("Download the install file from the latest release.", None),
            ("Turn the device off and connect your computer to it with a network cable.", None),
            ("Hold the reset pinhole and power the device on. Let go when its screen tells you to.", None),
            ("Set your computer’s address to 192.168.1.2, open this address and upload the file:", "192.168.1.1"),
            (f"Wait about three minutes. It restarts into {BRAND['name']} and shows a code to create your password.", None),
        ],
        "faq_lbl": "Questions", "faq_h": "Before you flash",
        "faq": [
            ("Can I go back to the original firmware?", f"Yes. {BRAND['name']} never writes the bootloader or the recovery mode, so GL.iNet’s firmware installs back through the same recovery page."),
            ("Does it need the internet?", "No. It works on your local network. It only goes online to check for updates, and you can turn that off."),
            ("Will my settings carry over?", f"No. {BRAND['name']} starts fresh, like after a factory reset: you set the password and network again."),
            ("Is it free?", "Free to use. The source is open to read and build under the PolyForm Shield licence, which only forbids selling it or making a competing product from it."),
        ],
        "built_lbl": "Built on open source",
        "built": f"{BRAND['name']} stands on the work of PiKVM (kvmd), Linux, Buildroot, Rockchip MPP, Janus and LVGL, with credit and licences in every release.",
        "f_source": "Source", "f_releases": "Releases", "f_license": "Licence",
        "f_note": "An independent project, not affiliated with GL.iNet or PiKVM. Product names are trademarks of their owners.",
        "guide": f"{REPO}/blob/main/docs/user/install.md",
    },
    "pt": {
        "html_lang": "pt-BR",
        "title": f"{BRAND['name']}: firmware aberto para o GL.iNet Comet Pro",
        "desc": "Troque o software de fábrica do KVM GL.iNet Comet Pro (RM10) por um sistema aberto feito sobre o PiKVM. Sem nuvem, atualização segura, sempre dá para voltar.",
        "skip": "Pular para o conteúdo", "nav_label": "Seções", "lang_label": "Idioma",
        "nav": [("what", "O que é"), ("features", "Recursos"), ("install", "Instalar"), ("faq", "Perguntas")],
        "tape": "FIRMWARE ABERTO · GL.iNet COMET PRO (RM10)",
        "h1": "Seu KVM. Seu rack. Sem nuvem.",
        "lead": f"O {BRAND['name']} substitui o software de fábrica do GL.iNet Comet Pro. Você tem o PiKVM completo no navegador, uma tela frontal que ajuda e atualizações que não te deixam na mão. O aparelho nunca fala com a nuvem do fabricante.",
        "cta_install": "Como instalar", "cta_source": "Código no GitHub",
        "status_head": "Em desenvolvimento.",
        "status": "Roda todo dia num aparelho de teste. Experimente se você se sente à vontade gravando firmware; voltar ao original é sempre possível.",
        "front_alt": "A tela frontal do aparelho: a hora, o Wi-Fi, a temperatura, o endereço e a entrada HDMI.",
        "caption": "A tela frontal, como o aparelho desenha",
        "what_lbl": "O que é", "what_h": "Teclado, tela e mouse de um computador que está em outro lugar",
        "what_p": "Um KVM por IP se liga ao computador como um monitor e um teclado, e deixa você usar esse computador pelo navegador. Funciona antes de o sistema operacional subir: dá para consertar um servidor que não liga, mexer na BIOS ou instalar um sistema novo sem ir até o rack.",
        "how": [
            ("Ligue os cabos", "HDMI e USB do aparelho ao computador que você quer acessar, e um cabo de rede ou Wi-Fi."),
            ("Abra o endereço", "A tela frontal mostra o endereço. Abra em qualquer navegador da sua rede."),
            ("Use o computador", "Veja a tela dele, digite e clique como se estivesse lá, do liga ao desktop."),
        ],
        "feat_lbl": "Recursos", "feat_h": "O que muda quando você troca",
        "feats": [
            ("PRIVACIDADE", "Sem nuvem, sem telefonar para casa", "Sem conta no fabricante, túnel remoto ou checagens em segundo plano. O aparelho só fala com o que você mandar."),
            ("CONTROLE REMOTO", "O PiKVM completo no navegador", "Vídeo até 4K a 30 quadros por segundo, teclado, mouse e pendrives virtuais, do projeto aberto PiKVM."),
            ("TELA FRONTAL", "Uma tela frontal que ajuda", "Relógio, estado da rede, Wi-Fi configurado na tela ou pelo celular, e a entrada HDMI com prévia ao vivo. Em português e inglês."),
            ("ATUALIZAÇÕES", "Atualizações que não te deixam na mão", "O aparelho guarda duas cópias do sistema. Uma versão nova sobe uma vez como teste e só fica se funcionar; se não, o aparelho volta sozinho."),
            ("CONFIANÇA", "Assinado, nunca travado", "Toda versão é assinada. O aparelho diz se um arquivo é assinado pelo projeto e ainda deixa você instalar o seu, depois de um aviso."),
            ("SEU APARELHO", "Sempre dá para voltar", "O modo de recuperação de fábrica nunca é tocado, então o firmware original da GL.iNet volta pelo mesmo caminho."),
        ],
        "inst_lbl": "Instalar", "inst_h": "Instale em uns cinco minutos",
        "inst_p": "Você precisa do aparelho, um computador com porta de rede (ou adaptador USB de rede), um cabo e um alfinete para o furo do reset. São os passos de recuperação da própria GL.iNet, com o nosso arquivo no lugar do deles.",
        "inst_dl": "Baixar o arquivo de instalação", "inst_guide": "Guia completo (em inglês)",
        "inst_back": "Mudou de ideia? Os mesmos passos com o arquivo de firmware da GL.iNet trazem o original de volta.",
        "steps": [
            ("Baixe o arquivo de instalação da versão mais recente.", None),
            ("Desligue o aparelho e ligue o computador nele com um cabo de rede.", None),
            ("Segure o reset com o alfinete e ligue o aparelho. Solte quando a tela pedir.", None),
            ("Ponha o endereço do computador em 192.168.1.2, abra este endereço e envie o arquivo:", "192.168.1.1"),
            (f"Espere uns três minutos. Ele reinicia no {BRAND['name']} e mostra um código para criar sua senha.", None),
        ],
        "faq_lbl": "Perguntas", "faq_h": "Antes de gravar",
        "faq": [
            ("Dá para voltar ao firmware original?", f"Sim. O {BRAND['name']} nunca grava o bootloader nem o modo de recuperação, então o firmware da GL.iNet volta pela mesma página de recuperação."),
            ("Precisa de internet?", "Não. Funciona na sua rede local. Só vai à internet para procurar atualizações, e isso pode ser desligado."),
            ("Minhas configurações vêm junto?", f"Não. O {BRAND['name']} começa do zero, como depois de um reset de fábrica: você cria a senha e configura a rede de novo."),
            ("É grátis?", "De graça para usar. O código é aberto para ler e compilar sob a licença PolyForm Shield, que só proíbe vender ou fazer um produto concorrente com ele."),
        ],
        "built_lbl": "Feito sobre código aberto",
        "built": f"O {BRAND['name']} se apoia no trabalho do PiKVM (kvmd), Linux, Buildroot, Rockchip MPP, Janus e LVGL, com créditos e licenças em toda versão.",
        "f_source": "Código", "f_releases": "Versões", "f_license": "Licença",
        "f_note": "Projeto independente, sem vínculo com a GL.iNet ou o PiKVM. Nomes de produtos são marcas dos seus donos.",
        "guide": f"{REPO}/blob/main/docs/user/install.md",
    },
}


def page(lang: str) -> str:
    t = T[lang]
    e = escape
    up = "" if lang == "en" else "../"
    a = f"{up}assets/"
    nav = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in t["nav"])
    how = "".join(
        f'<li class="card step"><span class="num" aria-hidden="true">{k}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>'
        for k, (h, p) in enumerate(t["how"], 1))
    feats = "".join(
        f'<div class="card"><div class="tag"><span class="led g" aria-hidden="true"></span><span class="lbl">{e(tag)}</span></div><h3>{e(h)}</h3><p>{e(p)}</p></div>'
        for tag, h, p in t["feats"])
    steps = "".join(
        f'<li><span class="num" aria-hidden="true">{k}</span><p>{e(p)}'
        + (f' <a class="ip" href="http://{ip}/">{ip}</a>' if ip else "") + "</p></li>"
        for k, (p, ip) in enumerate(t["steps"], 1))
    faq = "".join(f'<div class="card"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in t["faq"])
    en_cur = "true" if lang == "en" else "false"
    pt_cur = "true" if lang == "pt" else "false"
    url = BRAND["site"] + ("" if lang == "en" else "pt/")
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="theme-color" content="#121110">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{BRAND['site']}">
<link rel="alternate" hreflang="pt-BR" href="{BRAND['site']}pt/">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BRAND['site']}assets/icon.png">
<link rel="icon" href="{a}icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{a}icon.png">
<link rel="preload" href="{a}fonts/SpaceGrotesk-Bold.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{a}site.css">
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="top">
<div class="wrap">
<a class="logo" href="#main"><img src="{a}mark.svg" alt="" width="46" height="25"><span>{e(BRAND['name'])}</span></a>
<nav class="nav" aria-label="{e(t['nav_label'])}">{nav}</nav>
<div class="seg" role="group" aria-label="{e(t['lang_label'])}"><a href="{up or './'}" hreflang="en" lang="en" aria-current="{en_cur}">EN</a><a href="{'./' if lang == 'pt' else 'pt/'}" hreflang="pt-BR" lang="pt-BR" aria-current="{pt_cur}">PT</a></div>
<a class="btn sec small" href="{REPO}">GitHub</a>
</div>
</header>

<main id="main">
<section class="wrap hero">
<div class="copy">
<span class="tape">{e(t['tape'])}</span>
<h1>{e(t['h1'])}</h1>
<p class="p lead">{e(t['lead'])}</p>
<div class="btns"><a class="btn pri" href="#install">{e(t['cta_install'])}</a><a class="btn sec" href="{REPO}">{e(t['cta_source'])}</a></div>
<p class="status"><span class="led a" aria-hidden="true"></span><span><b>{e(t['status_head'])}</b> {e(t['status'])}</span></p>
</div>
<figure class="unit">
<div class="plate">
<div class="ear" aria-hidden="true"><span class="screw"></span><span class="screw"></span></div>
<div class="glass"><img src="{a}front-{lang}.png" width="456" height="180" alt="{e(t['front_alt'])}"></div>
<div class="ear" aria-hidden="true"><span class="screw"></span><span class="screw"></span></div>
</div>
<figcaption class="lbl">{e(t['caption'])}</figcaption>
</figure>
</section>

<section id="what" class="band">
<div class="wrap section">
<div class="head"><span class="lbl">{e(t['what_lbl'])}</span><h2>{e(t['what_h'])}</h2><p class="p">{e(t['what_p'])}</p></div>
<ol class="grid three">{how}</ol>
</div>
</section>

<section id="features" class="wrap section">
<div class="head"><span class="lbl">{e(t['feat_lbl'])}</span><h2>{e(t['feat_h'])}</h2></div>
<div class="grid">{feats}</div>
</section>

<section id="install" class="band">
<div class="wrap install">
<div class="copy">
<span class="lbl">{e(t['inst_lbl'])}</span><h2>{e(t['inst_h'])}</h2><p class="p">{e(t['inst_p'])}</p>
<div class="btns"><a class="btn pri" href="{REPO}/releases/latest">{e(t['inst_dl'])}</a><a class="btn sec" href="{t['guide']}">{e(t['inst_guide'])}</a></div>
<p class="back">{e(t['inst_back'])}</p>
</div>
<ol class="steps">{steps}</ol>
</div>
</section>

<section id="faq" class="wrap section">
<div class="head"><span class="lbl">{e(t['faq_lbl'])}</span><h2>{e(t['faq_h'])}</h2></div>
<div class="grid two">{faq}</div>
<div class="built"><span class="lbl">{e(t['built_lbl'])}</span><p class="p">{e(t['built'])}</p></div>
</section>
</main>

<footer class="foot">
<div class="wrap">
<span class="name">{e(BRAND['name'])}</span>
<a href="{REPO}">{e(t['f_source'])}</a>
<a href="{REPO}/releases">{e(t['f_releases'])}</a>
<a href="{REPO}/blob/main/LICENSE.md">{e(t['f_license'])}</a>
<span class="note">{e(t['f_note'])}</span>
</div>
</footer>
</body>
</html>
"""


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    (root / "index.html").write_text(page("en"), encoding="utf-8")
    (root / "pt").mkdir(exist_ok=True)
    (root / "pt" / "index.html").write_text(page("pt"), encoding="utf-8")
    print("wrote index.html and pt/index.html")
