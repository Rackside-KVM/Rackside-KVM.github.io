#!/usr/bin/env python3
"""Writes index.html (English) and pt/index.html (Portuguese) from one template.

The pages are plain files that GitHub Pages serves as they are; run this after changing the text and
commit what it writes. The design is the "Website: landing page" board of the Rackside OS canvas.
"""
import json
import hashlib
from html import escape
from pathlib import Path

# The project's name and addresses live here only.
BRAND = {
    "name": "Rackside OS",
    "site": "https://rackside-kvm.github.io/",
    "repo": "https://github.com/Rackside-KVM/Rackside-RM10",
    # The docs link each guide to its source file for edits; False leaves those links out (private repo).
    "repo_public": True,
}
REPO = BRAND["repo"]
# The version the newest features came in, on their tiles ("NEW IN 0.29").
NEW = "0.29"
N = BRAND["name"]

T = {
    "en": {
        "html_lang": "en",
        "title": f"{N}: open firmware for the GL.iNet Comet Pro",
        "desc": "Replace the factory software of the GL.iNet Comet Pro (RM10) KVM with an open system built on PiKVM. 4K at 60 Hz, lossless video, no cloud, always reversible.",
        "skip": "Skip to content", "nav_label": "Sections", "lang_label": "Language",
        "nav": [("what", "What it is"), ("features", "Features"), ("open", "Inside"), ("install", "Install"), ("faq", "Questions"), ("releases", "Releases")],
        "nav_docs": "Docs",
        "tape": "OPEN FIRMWARE · GL.iNet COMET PRO (RM10)",
        "h1": "Your KVM. Your rack. No cloud.",
        "lead": f"{N} replaces the factory software of the GL.iNet Comet Pro. You get the full PiKVM in your browser with lossless video, 4K at 60 Hz on your monitor, a front screen that helps, and updates that cannot leave you stranded. The device never talks to a vendor cloud.",
        "cta_install": "How to install", "cta_source": "Source on GitHub",
        "status_head": "In development.",
        "status": "It runs every day on a test unit. Try it if you are comfortable with a command line; going back to the original is always possible.",
        "tour_label": "Front screen tour", "tour_pause": "Pause the tour", "tour_play": "Play the tour",
        "tour": [
            ("main", "Home", "The time, the network, the temperature and the HDMI input at a glance. The eye counts who is watching remotely.",
             "Home screen: the time 17:39, Wi-Fi Home 5G, 57 °C, the address 192.168.1.187, and 3840×2160 at 60 Hz in SDR on the HDMI input."),
            ("panel", "Panel", "One tap from home: clock, network, Wi-Fi, HDMI input, access (SSH and serial console), display, device and lock.",
             "The panel: Clock, Network, Wi-Fi, HDMI input, Access, Display, Device and Lock."),
            ("phonestep1", "Wi-Fi", "No keyboard on a 2-inch screen: scan the code with your phone and pick your network there.",
             "Join with your phone: a QR code with the device's own network name and password."),
            ("hdmi", "HDMI", "What the computer is sending, who is watching, and a live preview on the device itself.",
             "HDMI input: 3840 × 2160 at 60 Hz in SDR, one person watching, HDMI out closed, a Preview button."),
            ("update", "Update", "New versions show up on the screen. Hold Install; if the new version does not start, the device goes back.",
             "Software update: 0.3.0 available, signed, 52 MB, with an Install button."),
        ],
        "what_lbl": "What it is", "what_h": "A keyboard, screen and mouse for a computer that is somewhere else",
        "what_p": "A KVM over IP plugs into a computer like a monitor and a keyboard would, and lets you use that computer from a browser. It works before the operating system starts, so you can fix a server that does not boot, change BIOS settings or install a new system without walking to the rack.",
        "kvm_label": "The picture travels from the computer to your browser; your keys and clicks travel back.",
        "kvm_nodes": [("Your browser", "anywhere on your network"), ("Comet Pro", N), ("The computer", "server, PC, anything with HDMI")],
        "kvm_links": ["NETWORK", "HDMI + USB"],
        "kvm_pic": "Picture, to you", "kvm_keys": "Keys and clicks, to the computer",
        "how": [
            ("Plug it in", "HDMI and USB from the device to the computer you want to reach, and a network cable or Wi-Fi."),
            ("Open its address", "The front screen shows the address. Open it in any browser on your network."),
            ("Use the computer", "See its screen and type and click as if you were there, from power-on to desktop."),
        ],
        "feat_lbl": "Features", "feat_h": "What changes when you switch",
        # The features bento (board "Website: features section, two directions", A). NEW is the version the
        # new tiles came in: change it, and which tiles are new, when the next big feature arrives.
        "bento": {
            "new": "NEW IN {v}",
            "modes": ("VIDEO MODES", "4K at 60 Hz. 1080p at 120 Hz.", "On a monitor that takes them, straight through the device. The computer finds both by itself, with nothing to set up. The original firmware stops at 4K 30 Hz.",
                      (("4K · original firmware", "30 Hz", 25, "old"), (f"4K · {N}", "60 Hz", 50, "now"), (f"1080p · {N}", "120 Hz", 100, "now")),
                      "In the browser, 4K at 60 Hz arrives as 1080p at 60, and 1080p at 120 as it is."),
            "exact": ("LOSSLESS", "Every pixel, exactly", "While you read, type or move the mouse, the browser shows the pixels the device captures, with no blur around the letters. When a lot moves, as in a video, the picture is compressed, and it is exact again a moment later.",
                      ("Compressed", "Lossless")),
            "hdr": ("HDR", "HDR from the computer", "With an HDR monitor on the device’s HDMI output, the computer can send HDR. The KVM page shows it in HDR in browsers that can, and converts it to normal colours in the rest.",
                    ("Chrome, Edge", "Safari, others"), ("0", "100 nits", "203 · white", "1000 nits")),
            "monitor": ("YOUR MONITOR", "Your monitor, by name", "The computer sees the monitor on the device’s HDMI output with its own name and colour profile.",
                        (("name", "STUDIO 27 HDR"), ("colours", "BT.2020 · sRGB · gamma 2.2"), ("HDR", "HDR10 · 10-bit"), ("through", N))),
            "delay": ("LATENCY", "On its way in a blink", (("At 60 Hz", "21 ms", 100), ("At 1080p 120 Hz", "13.5 ms", 64)),
                      "From the start of a frame to sending it, measured inside the device. Your network and your browser add theirs."),
            "remote": ("REMOTE CONTROL", "The full PiKVM in your browser", "Picture, sound, keyboard, mouse and virtual USB drives, from the open-source PiKVM project.",
                       (("The computer sends", "The browser shows"), ("4K 60 Hz", "1080p 60 fps"), ("4K 30 Hz", "4K 30 fps"), ("1080p 120 Hz", "1080p 120 fps")),
                       "4K at 60 Hz goes whole to your monitor. The device cannot compress it that fast for the browser, so there it arrives as 1080p."),
            "screen": ("FRONT SCREEN", "A front screen that helps", "Clock, network, Wi-Fi from the screen or your phone, and a live preview of the HDMI input.",
                       "The front screen: clock, date, Wi-Fi, temperature, time running, address, HDMI input and viewers"),
            "privacy": ("PRIVACY", "No cloud, no phone-home",
                        (("Vendor account, remote tunnel, remote terminal", "NONE", ""), ("SSH, until you add your key", "OFF", ""),
                         ("Time, update check, PiKVM’s STUN server", "ONLY THESE", "g"))),
            "updates": ("UPDATES", "Updates that cannot strand you", ("0.2.0 · kept", "0.3.0 · trial"),
                        "A new version starts once as a trial and stays only if it works."),
            "trust": ("TRUST", "Signed, never locked", "ML-DSA-65 · SIGNED", "Your own build still installs, after a warning."),
            "device": ("YOUR DEVICE", "Always reversible", "U-Boot and its factory recovery mode never change, so GL.iNet’s own recovery always puts the original firmware back."),
        },
        "upd_lbl": "Updates", "upd_h": "Watch an update go wrong, safely",
        "upd_p": "The device has two places for the system, A and B. A new version goes into the one not in use and starts once as a trial. Pick how the trial ends.",
        "upd_out_label": "How the trial ends", "upd_ok": "It starts", "upd_fail": "It does not start", "upd_replay": "Replay",
        "upd_steps": [
            ("Download and check", "0.3.0 is written into B while 0.2.0 keeps running from A. The signature and the SHA-256 are checked before anything else."),
            ("Restart as a trial", "The device starts from B once. Video and the web page come back in about a minute."),
        ],
        "upd_end_ok": ("It stays", "0.3.0 started, so B becomes the system. A keeps 0.2.0 for the next update."),
        "upd_end_fail": ("It goes back by itself", "0.3.0 did not start, so the device starts from A again, with your settings, and tells you on the web page."),
        "slot": "SLOT", "s_running": "running", "s_writing": "writing · checking", "s_trial": "trial start",
        "s_empty": "free", "s_kept": "kept for next time", "s_failed": "did not start", "s_back": "running again",
        "s_boot": "starts from",
        "web_where": "ON THE WEB PAGE · SYSTEM",
        "web_msg": "The last new version did not start, so the device went back to this one. The boot log is in the downloaded logs.",
        "shot_verifying": "Software update: checking the signature and SHA-256, then it restarts on its own.",
        "shot_restarting": "Software update: restarting into 0.3.0, about a minute.",
        "shot_main": "Home screen after the update, running normally.",
        "talk_lbl": "Privacy", "talk_h": "Who your device talks to",
        "talk_p": "Everything it connects to on its own, and what we took out. Nothing here needs an account.",
        "talk_yes": "TALKS TO", "talk_no": "TAKEN OUT",
        "talk_dev": "Comet Pro", "talk_dev2": N,
        "yes": [
            ("Your browser and your phone", "On your own network. This is the KVM."),
            ("Time servers", "The board has no clock battery. Your network's own server when it offers one, pool.ntp.org when not."),
            ("Release check on GitHub", "Once a day, to show new versions. You can turn it off."),
            ("Google's STUN server", "Every 10 seconds, as PiKVM does. It only tells the device its public address, so the video can reach you through a router."),
        ],
        "no": [
            ("GL.iNet's cloud", "The GoodCloud agent, its AstroWarp tunnel, the P2P daemon and the cloud link monitor."),
            ("Remote terminal", "A root shell reachable through GL.iNet's servers (rtty)."),
            ("Factory test webhook", "A test that sent the device's address and network to an outside server."),
            ("Script runner", "A startup hook that ran any script from the writable area as root."),
        ],
        "open_lbl": "Inside", "open_h": "What we took out, and what we kept",
        "open_p": f"{N} is built from source: our own Linux, the original PiKVM and our own apps. Of the factory firmware, only what cannot be rebuilt stays, and every piece is named below.",
        "rep_h": "Replaced with published source", "rep_note": "Closed program from the factory firmware, and what runs in its place.",
        "rep": [
            ("Vendor web interface", "PiKVM's own web interface"),
            ("Vendor front screen app", "Our app, in C with LVGL"),
            ("Closed WebRTC engine (gl‑pion)", "Janus, as in PiKVM"),
            ("Closed video library (Rockit)", "Rockchip's open MPP encoder in ustreamer"),
            ("Closed HDMI splitter tool", "Our lt86102d, which also fixes the stuck 1080p"),
            ("Vendor's Linux fork", "Rockchip's public kernel"),
        ],
        "keep_h": "Open source we build on",
        "keep": [
            ("PiKVM kvmd and ustreamer", "GPL-3.0"), ("Linux", "GPL-2.0"), ("Buildroot", "GPL-2.0"),
            ("Janus", "GPL-3.0"), ("Rockchip MPP", "Apache-2.0"), ("LVGL", "MIT"), ("nginx", "BSD-2"),
            ("AIC8800 Wi-Fi driver", "GPL-2.0"),
        ],
        "closed_h": "Closed, because it cannot be rebuilt",
        "closed": [
            ("Wi-Fi and Bluetooth chip firmware", "AICSemi", "It runs inside the chip; Linux only hands it over at power-up, as in every distribution."),
            ("Bootloader and recovery mode", "Rockchip, GL.iNet", "Never written by us. It is how you can always go back, and its install screens are reused."),
            ("HDMI capture chip firmware", "Lontium", "It lives in the chip and is never touched."),
        ],
        "closed_note": "The source repository holds none of these files: a build takes them from the vendor image you download. Release images include them, credited.",
        "inst_lbl": "Install", "inst_h": "Install in about five minutes",
        "inst_p": "You need the device on GL.iNet’s firmware, online, and a computer on the same network. One command installs it over SSH. It writes the system and the boot partition only: U-Boot and its recovery mode stay as they are.",
        "inst_dl": "Full guide", "inst_guide": "Read the installer",
        "inst_back": "Changed your mind? GL.iNet’s own recovery mode and firmware file put the original back.",
        "steps": [
            ("Find the device’s address on its front screen.", None),
            ("On a computer on the same network, run this, with that address. The password is the one of GL.iNet’s web page:", "ssh -t root@<address> 'curl -fsSLo /tmp/install.sh https://rackside-kvm.github.io/install.sh && sh /tmp/install.sh'"),
            ("The installer checks the signature of the newest release and asks you to type yes.", None),
            (f"It installs and restarts into {N}, then shows a code to create your password.", None),
        ],
        "shot_setup": "Setup code 481 902, to type on the web page and create the admin password.",
        "faq_lbl": "Questions", "faq_h": "Before you install",
        "rel_lbl": "Releases", "rel_h": "Every version, with its image",
        "rel_p": "The newest first. Each one is signed, and the device checks the signature before it installs. The notes are in English, from the project’s history.",
        "rel_all": "All releases on GitHub", "rel_from": "This list comes from GitHub: your browser asks api.github.com for it when you open the page.",
        "rel_t": {"wait": "Asking GitHub for the versions…", "fail": "GitHub did not answer right now.", "none": "No version with an image yet.",
                  "latest": "LATEST", "signed": "Signed", "unsigned": "Not signed", "image": "System image", "boot": "Boot image",
                  "sources": "Sources", "notes": "Notes and files",
                  "groups": {"Features": "New", "Bug Fixes": "Fixed", "Performance Improvements": "Faster", "Reverts": "Undone", "BREAKING CHANGES": "Changes how it works"}},
        "faq": [
            ("Can I go back to the original firmware?", f"Yes. {N} never changes U-Boot or its recovery mode, so GL.iNet’s firmware installs back through GL.iNet’s own recovery page."),
            ("Does it need the internet?", "No. It works on your local network. With internet it goes online for the time, the update check (you can turn it off) and the STUN server PiKVM uses for video."),
            ("Will my settings carry over?", f"No. {N} starts fresh, like after a factory reset: you set the password and network again."),
            ("Is it free?", "Free to use. The source is open to read and build under the PolyForm Shield licence, which only forbids selling it or making a competing product from it."),
        ],
        "thx_lbl": "Thanks", "thx_h": "Built on PiKVM",
        "thx_p": f"{N} exists because of PiKVM, the open-source KVM over IP by Maxim Devaev and its community. The web interface, the video and the remote control you use every day are their work, built over years and shared with everyone. Thank you for an amazing project. If {N} is useful to you, PiKVM deserves your support too.",
        "thx_links": [("pikvm.org", "https://pikvm.org"), ("Documentation", "https://docs.pikvm.org"), ("GitHub", "https://github.com/pikvm/pikvm"), ("Support PiKVM", "https://pikvm.org/support")],
        "f_pikvm": "Built on PiKVM",
        "f_source": "Source", "f_releases": "Releases", "f_license": "Licence",
        "f_note": "An independent project, not affiliated with GL.iNet or PiKVM. Product names are trademarks of their owners.",
        "guide": "docs/install.html",
    },
    "pt": {
        "html_lang": "pt-BR",
        "title": f"{N}: firmware aberto para o GL.iNet Comet Pro",
        "desc": "Troque o software de fábrica do KVM GL.iNet Comet Pro (RM10) por um sistema aberto feito sobre o PiKVM. 4K a 60 Hz, vídeo sem perdas, sem nuvem, sempre dá para voltar.",
        "skip": "Pular para o conteúdo", "nav_label": "Seções", "lang_label": "Idioma",
        "nav": [("what", "O que é"), ("features", "Recursos"), ("open", "Por dentro"), ("install", "Instalar"), ("faq", "Perguntas"), ("releases", "Versões")],
        "nav_docs": "Guia",
        "tape": "FIRMWARE ABERTO · GL.iNet COMET PRO (RM10)",
        "h1": "Seu KVM. Seu rack. Sem nuvem.",
        "lead": f"O {N} substitui o software de fábrica do GL.iNet Comet Pro. Você tem o PiKVM completo no navegador com vídeo sem perdas, 4K a 60 Hz no seu monitor, uma tela frontal que ajuda e atualizações que não te deixam na mão. O aparelho nunca fala com a nuvem do fabricante.",
        "cta_install": "Como instalar", "cta_source": "Código no GitHub",
        "status_head": "Em desenvolvimento.",
        "status": "Roda todo dia num aparelho de teste. Experimente se você se sente à vontade com a linha de comando; voltar ao original é sempre possível.",
        "tour_label": "Tour pela tela frontal", "tour_pause": "Pausar o tour", "tour_play": "Tocar o tour",
        "tour": [
            ("main", "Início", "A hora, a rede, a temperatura e a entrada HDMI de relance. O olho conta quem está assistindo de longe.",
             "Tela inicial: a hora 17:39, Wi-Fi Home 5G, 57 °C, o endereço 192.168.1.187, e 3840×2160 a 60 Hz em SDR na entrada HDMI."),
            ("panel", "Painel", "A um toque do início: relógio, rede, Wi-Fi, entrada HDMI, acesso (SSH e console serial), tela, aparelho e bloqueio.",
             "O painel: Relógio, Rede, Wi-Fi, Entrada HDMI, Acesso, Tela, Aparelho e Bloquear."),
            ("phonestep1", "Wi-Fi", "Sem teclado numa tela de 2 polegadas: leia o código com o celular e escolha a sua rede por lá.",
             "Entrar pelo celular: um QR code com o nome e a senha da rede do próprio aparelho."),
            ("hdmi", "HDMI", "O que o computador está mandando, quem está assistindo, e uma prévia ao vivo no próprio aparelho.",
             "Entrada HDMI: 3840 × 2160 a 60 Hz em SDR, uma pessoa assistindo, saída HDMI fechada, botão de prévia."),
            ("update", "Atualizar", "Versões novas aparecem na tela. Segure Instalar; se a versão nova não subir, o aparelho volta.",
             "Atualização: 0.3.0 disponível, assinada, 52 MB, com botão Instalar."),
        ],
        "what_lbl": "O que é", "what_h": "Teclado, tela e mouse de um computador que está em outro lugar",
        "what_p": "Um KVM por IP se liga ao computador como um monitor e um teclado, e deixa você usar esse computador pelo navegador. Funciona antes de o sistema operacional subir: dá para consertar um servidor que não liga, mexer na BIOS ou instalar um sistema novo sem ir até o rack.",
        "kvm_label": "A imagem vai do computador até o seu navegador; suas teclas e cliques fazem o caminho de volta.",
        "kvm_nodes": [("Seu navegador", "em qualquer lugar da sua rede"), ("Comet Pro", N), ("O computador", "servidor, PC, o que tiver HDMI")],
        "kvm_links": ["REDE", "HDMI + USB"],
        "kvm_pic": "Imagem, para você", "kvm_keys": "Teclas e cliques, para o computador",
        "how": [
            ("Ligue os cabos", "HDMI e USB do aparelho ao computador que você quer acessar, e um cabo de rede ou Wi-Fi."),
            ("Abra o endereço", "A tela frontal mostra o endereço. Abra em qualquer navegador da sua rede."),
            ("Use o computador", "Veja a tela dele, digite e clique como se estivesse lá, do liga ao desktop."),
        ],
        "feat_lbl": "Recursos", "feat_h": "O que muda quando você troca",
        "bento": {
            "new": "NOVO NA {v}",
            "modes": ("MODOS DE VÍDEO", "4K a 60 Hz. 1080p a 120 Hz.", "Num monitor que aceita, direto pelo aparelho. O computador encontra os dois sozinho, sem configurar nada. O firmware original para em 4K 30 Hz.",
                      (("4K · firmware original", "30 Hz", 25, "old"), (f"4K · {N}", "60 Hz", 50, "now"), (f"1080p · {N}", "120 Hz", 100, "now")),
                      "No navegador, o 4K a 60 Hz chega como 1080p a 60, e o 1080p a 120 chega como é."),
            "exact": ("SEM PERDAS", "Cada pixel, exato", "Enquanto você lê, digita ou move o mouse, o navegador mostra os pixels que o aparelho captura, sem borrão em volta das letras. Quando muita coisa se move, como num vídeo, a imagem é comprimida, e volta a ser exata logo depois.",
                      ("Comprimido", "Sem perdas")),
            "hdr": ("HDR", "HDR do computador", "Com um monitor HDR na saída HDMI do aparelho, o computador pode mandar HDR. A página do KVM mostra em HDR nos navegadores que conseguem e converte para cores normais nos outros.",
                    ("Chrome, Edge", "Safari, outros"), ("0", "100 nits", "203 · branco", "1000 nits")),
            "monitor": ("SEU MONITOR", "Seu monitor, pelo nome", "O computador vê o monitor na saída HDMI do aparelho com o nome e o perfil de cor dele.",
                        (("nome", "STUDIO 27 HDR"), ("cores", "BT.2020 · sRGB · gama 2.2"), ("HDR", "HDR10 · 10 bits"), ("passa por", N))),
            "delay": ("LATÊNCIA", "Sai num piscar de olhos", (("A 60 Hz", "21 ms", 100), ("A 1080p 120 Hz", "13,5 ms", 64)),
                      "Do começo de um quadro até o envio, medido dentro do aparelho. A sua rede e o navegador somam o tempo deles."),
            "remote": ("CONTROLE REMOTO", "O PiKVM completo no navegador", "Imagem, som, teclado, mouse e pendrives virtuais, do projeto aberto PiKVM.",
                       (("O computador manda", "O navegador mostra"), ("4K 60 Hz", "1080p 60 fps"), ("4K 30 Hz", "4K 30 fps"), ("1080p 120 Hz", "1080p 120 fps")),
                       "O 4K a 60 Hz vai inteiro para o seu monitor. O aparelho não consegue comprimir tão rápido para o navegador, então lá ele chega em 1080p."),
            "screen": ("TELA FRONTAL", "Uma tela frontal que ajuda", "Relógio, rede, Wi-Fi pela tela ou pelo celular, e uma prévia ao vivo da entrada HDMI.",
                       "A tela frontal: relógio, data, Wi-Fi, temperatura, tempo ligado, endereço, entrada HDMI e quem assiste"),
            "privacy": ("PRIVACIDADE", "Sem nuvem, sem telefonar para casa",
                        (("Conta no fabricante, túnel remoto, terminal remoto", "NENHUM", ""), ("SSH, até você adicionar a sua chave", "DESLIGADO", ""),
                         ("Hora, procura de atualizações, servidor STUN do PiKVM", "SÓ ESTES", "g"))),
            "updates": ("ATUALIZAÇÕES", "Atualizações que não te deixam na mão", ("0.2.0 · guardada", "0.3.0 · teste"),
                        "Uma versão nova sobe uma vez como teste e só fica se funcionar."),
            "trust": ("CONFIANÇA", "Assinado, nunca travado", "ML-DSA-65 · ASSINADO", "Uma imagem sua ainda instala, depois de um aviso."),
            "device": ("SEU APARELHO", "Sempre dá para voltar", "O U-Boot e o modo de recuperação de fábrica nunca mudam, então a recuperação da própria GL.iNet sempre traz o firmware original de volta."),
        },
        "upd_lbl": "Atualizações", "upd_h": "Veja uma atualização dar errado, sem perigo",
        "upd_p": "O aparelho tem dois lugares para o sistema, A e B. A versão nova vai para o que não está em uso e sobe uma vez como teste. Escolha como o teste termina.",
        "upd_out_label": "Como o teste termina", "upd_ok": "Ela sobe", "upd_fail": "Ela não sobe", "upd_replay": "Repetir",
        "upd_steps": [
            ("Baixa e confere", "A 0.3.0 é gravada no B enquanto a 0.2.0 segue rodando no A. A assinatura e o SHA-256 são conferidos antes de tudo."),
            ("Reinicia como teste", "O aparelho sobe pelo B uma vez. O vídeo e a página voltam em cerca de um minuto."),
        ],
        "upd_end_ok": ("Ela fica", "A 0.3.0 subiu, então o B vira o sistema. O A guarda a 0.2.0 para a próxima atualização."),
        "upd_end_fail": ("Ele volta sozinho", "A 0.3.0 não subiu, então o aparelho sobe pelo A de novo, com suas configurações, e avisa na página."),
        "slot": "LUGAR", "s_running": "rodando", "s_writing": "gravando · conferindo", "s_trial": "subida de teste",
        "s_empty": "livre", "s_kept": "guardada para a próxima", "s_failed": "não subiu", "s_back": "rodando de novo",
        "s_boot": "sobe por",
        "web_where": "NA PÁGINA WEB · SISTEMA",
        "web_msg": "A última versão nova não subiu, então o aparelho voltou para esta. O log da subida está nos logs baixados.",
        "shot_verifying": "Atualização: conferindo a assinatura e o SHA-256, depois reinicia sozinho.",
        "shot_restarting": "Atualização: reiniciando na 0.3.0, cerca de um minuto.",
        "shot_main": "Tela inicial depois da atualização, rodando normal.",
        "talk_lbl": "Privacidade", "talk_h": "Com quem o seu aparelho fala",
        "talk_p": "Tudo o que ele acessa por conta própria, e o que nós tiramos. Nada aqui pede conta.",
        "talk_yes": "FALA COM", "talk_no": "TIRAMOS",
        "talk_dev": "Comet Pro", "talk_dev2": N,
        "yes": [
            ("Seu navegador e seu celular", "Na sua própria rede. Isto é o KVM."),
            ("Servidores de hora", "A placa não tem bateria de relógio. O servidor da sua rede quando ela oferece um, pool.ntp.org quando não."),
            ("Checagem de versões no GitHub", "Uma vez por dia, para mostrar versões novas. Dá para desligar."),
            ("Servidor STUN do Google", "A cada 10 segundos, como o PiKVM faz. Ele só informa ao aparelho o endereço público dele, para a imagem chegar até você passando pelo roteador."),
        ],
        "no": [
            ("A nuvem da GL.iNet", "O agente GoodCloud, o túnel AstroWarp, o serviço P2P e o monitor de conexão com a nuvem."),
            ("Terminal remoto", "Um shell de root acessível pelos servidores da GL.iNet (rtty)."),
            ("Webhook do teste de fábrica", "Um teste que mandava o endereço e a rede do aparelho para um servidor de fora."),
            ("Executor de scripts", "Um gancho de inicialização que rodava como root qualquer script da área gravável."),
        ],
        "open_lbl": "Por dentro", "open_h": "O que tiramos, e o que ficou",
        "open_p": f"O {N} é compilado do código-fonte: nosso próprio Linux, o PiKVM original e os nossos apps. Do firmware de fábrica só fica o que não dá para refazer, e cada peça está nomeada aqui.",
        "rep_h": "Trocado por código publicado", "rep_note": "Programa fechado do firmware de fábrica, e o que roda no lugar dele.",
        "rep": [
            ("Interface web do fabricante", "A interface web do próprio PiKVM"),
            ("App da tela frontal do fabricante", "Nosso app, em C com LVGL"),
            ("Motor WebRTC fechado (gl‑pion)", "Janus, como no PiKVM"),
            ("Biblioteca de vídeo fechada (Rockit)", "O codificador aberto MPP da Rockchip no ustreamer"),
            ("Programa fechado do divisor HDMI", "Nosso lt86102d, que ainda corrige o 1080p travado"),
            ("Linux modificado do fabricante", "O kernel público da Rockchip"),
        ],
        "keep_h": "Código aberto em que nos apoiamos",
        "keep": [
            ("PiKVM kvmd e ustreamer", "GPL-3.0"), ("Linux", "GPL-2.0"), ("Buildroot", "GPL-2.0"),
            ("Janus", "GPL-3.0"), ("Rockchip MPP", "Apache-2.0"), ("LVGL", "MIT"), ("nginx", "BSD-2"),
            ("Driver Wi-Fi AIC8800", "GPL-2.0"),
        ],
        "closed_h": "Fechado, porque não dá para refazer",
        "closed": [
            ("Firmware do chip de Wi-Fi e Bluetooth", "AICSemi", "Roda dentro do chip; o Linux só entrega ao ligar, como em toda distribuição."),
            ("Bootloader e modo de recuperação", "Rockchip, GL.iNet", "Nunca gravamos. É por ele que sempre dá para voltar, e as telas de instalação dele são reaproveitadas."),
            ("Firmware do chip de captura HDMI", "Lontium", "Mora no chip e nunca é tocado."),
        ],
        "closed_note": "O repositório do código não guarda nenhum desses arquivos: a compilação tira eles da imagem do fabricante que você baixa. As imagens das versões trazem eles, com crédito.",
        "inst_lbl": "Instalar", "inst_h": "Instale em uns cinco minutos",
        "inst_p": "Você precisa do aparelho com o firmware da GL.iNet, ligado à internet, e de um computador na mesma rede. Um comando instala pelo SSH. Ele grava só o sistema e a partição de boot: o U-Boot e o modo de recuperação ficam como estão.",
        "inst_dl": "Guia completo", "inst_guide": "Ler o instalador",
        "inst_back": "Mudou de ideia? O modo de recuperação e o arquivo de firmware da própria GL.iNet trazem o original de volta.",
        "steps": [
            ("Veja o endereço do aparelho na tela frontal.", None),
            ("Num computador na mesma rede, rode isto, com esse endereço. A senha é a da página web da GL.iNet:", "ssh -t root@<endereço> 'curl -fsSLo /tmp/install.sh https://rackside-kvm.github.io/install.sh && sh /tmp/install.sh'"),
            ("O instalador confere a assinatura da versão mais nova e pede para você digitar yes.", None),
            (f"Ele instala e reinicia no {N}, e mostra um código para criar sua senha.", None),
        ],
        "shot_setup": "Código de configuração 481 902, para digitar na página e criar a senha de administrador.",
        "faq_lbl": "Perguntas", "faq_h": "Antes de instalar",
        "rel_lbl": "Versões", "rel_h": "Cada versão, com a sua imagem",
        "rel_p": "A mais nova primeiro. Toda versão é assinada, e o aparelho confere a assinatura antes de instalar. As notas ficam em inglês, do histórico do projeto.",
        "rel_all": "Todas as versões no GitHub", "rel_from": "Esta lista vem do GitHub: o seu navegador pede ao api.github.com quando você abre a página.",
        "rel_t": {"wait": "Perguntando as versões ao GitHub…", "fail": "O GitHub não respondeu agora.", "none": "Nenhuma versão com imagem ainda.",
                  "latest": "MAIS NOVA", "signed": "Assinada", "unsigned": "Sem assinatura", "image": "Imagem do sistema", "boot": "Imagem de boot",
                  "sources": "Fontes", "notes": "Notas e arquivos",
                  "groups": {"Features": "Novo", "Bug Fixes": "Corrigido", "Performance Improvements": "Mais rápido", "Reverts": "Desfeito", "BREAKING CHANGES": "Muda o funcionamento"}},
        "faq": [
            ("Dá para voltar ao firmware original?", f"Sim. O {N} nunca muda o U-Boot nem o modo de recuperação, então o firmware da GL.iNet volta pela página de recuperação da própria GL.iNet."),
            ("Precisa de internet?", "Não. Funciona na sua rede local. Com internet, vai lá para acertar a hora, procurar atualizações (dá para desligar) e consultar o servidor STUN que o PiKVM usa para o vídeo."),
            ("Minhas configurações vêm junto?", f"Não. O {N} começa do zero, como depois de um reset de fábrica: você cria a senha e configura a rede de novo."),
            ("É grátis?", "De graça para usar. O código é aberto para ler e compilar sob a licença PolyForm Shield, que só proíbe vender ou fazer um produto concorrente com ele."),
        ],
        "thx_lbl": "Agradecimento", "thx_h": "Feito sobre o PiKVM",
        "thx_p": f"O {N} existe por causa do PiKVM, o KVM over IP de código aberto de Maxim Devaev e da comunidade dele. A interface web, o vídeo e o controle remoto que você usa todo dia são trabalho deles, construído ao longo de anos e compartilhado com todo mundo. Obrigado pelo projeto incrível. Se o {N} te ajuda, o PiKVM merece o seu apoio também.",
        "thx_links": [("pikvm.org", "https://pikvm.org"), ("Documentação", "https://docs.pikvm.org"), ("GitHub", "https://github.com/pikvm/pikvm"), ("Apoiar o PiKVM", "https://pikvm.org/support")],
        "f_pikvm": "Feito sobre o PiKVM",
        "f_source": "Código", "f_releases": "Versões", "f_license": "Licença",
        "f_note": "Projeto independente, sem vínculo com a GL.iNet ou o PiKVM. Nomes de produtos são marcas dos seus donos.",
        "guide": "docs/install.html",
    },
}

# Line icons (24 px grid, stroke), drawn here so the site makes no third-party requests.
ICON = {
    "browser": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M3 8h18"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01"/><path d="M7 16.5h.01"/>',
    "pause": '<rect x="7" y="5" width="3.5" height="14" rx="1" fill="currentColor" stroke="none"/><rect x="13.5" y="5" width="3.5" height="14" rx="1" fill="currentColor" stroke="none"/>',
    "play": '<path d="M8 5l11 7-11 7z" fill="currentColor" stroke="none"/>',
    "replay": '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    "warn": '<path d="M12 3l10 18H2z"/><path d="M12 10v5"/><path d="M12 18v.5"/>',
    "arrow": '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "x": '<path d="M6 6l12 12"/><path d="M18 6L6 18"/>',
}


def icon(name: str, size: int = 24, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


def plate(inner: str, cls: str = "") -> str:
    """The rack unit around a front screen picture: ears with screws, the glass, the picture."""
    ear = '<div class="ear" aria-hidden="true"><span class="screw"></span><span class="screw"></span></div>'
    return f'<div class="plate {cls}">{ear}<div class="glass">{inner}</div>{ear}</div>'


def ver(name: str) -> str:
    """A short hash of an asset, added to its link so a browser fetches it again whenever it changes."""
    return hashlib.sha256((Path(__file__).resolve().parent / "assets" / name).read_bytes()).hexdigest()[:10]


# A letter as a screen draws it: how lit each pixel is, in tenths.
LETTER = ("0000000000", "0027997200", "0195005910", "0000000840", "0028999940", "0285000840", "0590000840", "0590003940", "0286037840", "0038983590", "0000000000")


def pixels(blur: bool) -> str:
    """The letter, pixel by pixel; blurred, as a video encoder leaves it: softer, with marks around the edges."""
    at = lambda x, y: int(LETTER[y][x]) if 0 <= y < len(LETTER) and 0 <= x < len(LETTER[0]) else 0
    cells = []
    for y in range(len(LETTER)):
        for x in range(len(LETTER[0])):
            v = at(x, y)
            if blur:
                near = sum(at(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
                v = .45 * v + .5 * near + (.9 if near and (x * 7 + y * 5) % 3 == 0 else 0)
            if v >= .2:
                cells.append(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" opacity="{min(v / 9, 1):.2f}"/>')
    return f'<svg viewBox="0 0 {len(LETTER[0])} {len(LETTER)}" fill="currentColor" shape-rendering="crispEdges">{"".join(cells)}</svg>'


def page(lang: str) -> str:
    t = T[lang]
    e = escape
    up = "" if lang == "en" else "../"
    a = f"{up}assets/"
    shot = lambda name: f"{a}screens/{name}-{lang}.png"
    thx = "".join(f'<a class="btn {"pri" if k == 0 else "sec"} small" href="{u}">{e(n)}</a>' for k, (n, u) in enumerate(t["thx_links"]))
    nav = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in t["nav"])
    nav += f'<a href="docs/">{e(t["nav_docs"])}</a>'

    # Hero: the front screen tour. Without script it shows the first screen and its caption.
    tour = t["tour"]
    HIDDEN, NOTAB = ' aria-hidden="true"', ' tabindex="-1"'
    tour_imgs = "".join(
        f'<img id="tour-{k}" class="shot{" on" if i == 0 else ""}" src="{shot(k)}" width="456" height="180" alt="{e(alt)}"'
        f'{"" if i == 0 else HIDDEN} decoding="async">'
        for i, (k, _, _, alt) in enumerate(tour))
    tour_tabs = "".join(
        f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="tour-{k}" '
        f'data-cap="{e(cap)}"{"" if i == 0 else NOTAB}><span>{e(label)}</span><i class="bar" aria-hidden="true"></i></button>'
        for i, (k, label, cap, _) in enumerate(tour))

    # What it is: the path of the picture and of the keys.
    nodes = t["kvm_nodes"]
    link = lambda label: (f'<div class="link" aria-hidden="true"><span class="lane pic"></span><span class="lane keys"></span>'
                          f'<span class="lbl">{e(label)}</span></div>')
    kvm = (f'<div class="kvm" role="img" aria-label="{e(t["kvm_label"])}">'
           f'<div class="node">{icon("browser", 28)}<b>{e(nodes[0][0])}</b><span>{e(nodes[0][1])}</span></div>'
           + link(t["kvm_links"][0]) +
           f'<div class="node dev"><img src="{a}mark.svg" alt="" width="56" height="30"><b>{e(nodes[1][0])}</b><span>{e(nodes[1][1])}</span></div>'
           + link(t["kvm_links"][1]) +
           f'<div class="node">{icon("server", 28)}<b>{e(nodes[2][0])}</b><span>{e(nodes[2][1])}</span></div>'
           '</div>'
           f'<div class="legend" aria-hidden="true"><span><i class="sw pic"></i>{e(t["kvm_pic"])}</span>'
           f'<span><i class="sw keys"></i>{e(t["kvm_keys"])}</span></div>')
    how = "".join(
        f'<li class="card step"><span class="num" aria-hidden="true">{k}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>'
        for k, (h, p) in enumerate(t["how"], 1))
    # Features: the bento, each tile with a small instrument; the new ones first and bigger.
    b = t["bento"]
    tag = lambda label, led="g", extra="": (f'<div class="tag"><span class="led {led}" aria-hidden="true"></span>'
                                            f'<span class="lbl">{e(label)}</span>{extra}</div>')
    o_, x_, l_, h_, m_, r_, s_, p_, u_, tr_, d_ = (b[k] for k in ("modes", "exact", "delay", "hdr", "monitor", "remote", "screen", "privacy", "updates", "trust", "device"))
    feats = (
        f'<div class="card t7 new">{tag(o_[0], "a", f'<span class="tape">{e(b["new"].format(v=NEW))}</span>')}'
        f'<h3 class="big">{e(o_[1])}</h3><p>{e(o_[2])}</p><div class="well rate modes">'
        + "".join(f'<div><div class="ticks"><span>{e(k)}</span><span>{e(v)}</span></div><div class="bar {c}" style="width:{w}%"></div></div>' for k, v, w, c in o_[3])
        + f'</div><p class="fine">{e(o_[4])}</p></div>'
        f'<div class="card t5 new">{tag(x_[0], "a")}<h3 class="big">{e(x_[1])}</h3><p>{e(x_[2])}</p>'
        f'<div class="well px" aria-hidden="true"><div>{pixels(True)}<span class="lbl">{e(x_[3][0])}</span></div>'
        f'<div class="on">{pixels(False)}<span class="lbl">{e(x_[3][1])}</span></div></div></div>'
        f'<div class="card t4 new">{tag(l_[0], "a")}<h3>{e(l_[1])}</h3><div class="rate">'
        + "".join(f'<div><div class="ticks"><span>{e(k)}</span><span>{e(v)}</span></div><div class="bar now" style="width:{w}%"></div></div>' for k, v, w in l_[2])
        + f'</div><p>{e(l_[3])}</p></div>'
        f'<div class="card t4">{tag(r_[0])}<h3>{e(r_[1])}</h3><p>{e(r_[2])}</p><table class="well sent"><thead><tr><th scope="col">{e(r_[3][0][0])}</th><th scope="col">{e(r_[3][0][1])}</th></tr></thead><tbody>'
        + "".join(f'<tr><td>{e(a)}</td><td>{e(z)}</td></tr>' for a, z in r_[3][1:])
        + f'</tbody></table><p class="fine">{e(r_[4])}</p></div>'
        f'<div class="card t4">{tag(s_[0])}<img class="fscreen" src="{shot("main")}" width="456" height="180" alt="{e(s_[3])}" loading="lazy" decoding="async">'
        f'<h3>{e(s_[1])}</h3><p>{e(s_[2])}</p></div>'
        f'<div class="card t7">{tag(h_[0])}<h3 class="big">{e(h_[1])}</h3><p>{e(h_[2])}</p>'
        f'<div class="well nits-box" aria-hidden="true"><div class="nrow"><span class="lbl">{e(h_[3][0])}</span><div class="nits"></div></div>'
        f'<div class="nrow"><span class="lbl">{e(h_[3][1])}</span><div><div class="nits sdr"></div><div class="ticks">'
        + "".join(f"<span>{e(x)}</span>" for x in h_[4]) + '</div></div></div></div></div>'
        f'<div class="card t5">{tag(m_[0])}<h3 class="big">{e(m_[1])}</h3><p>{e(m_[2])}</p>'
        '<dl class="well edid">' + "".join(f'<dt>{e(k)}</dt><dd{" class=on" if i == 3 else ""}>{e(v)}</dd>' for i, (k, v) in enumerate(m_[3])) + '</dl></div>'
        f'<div class="card t5">{tag(p_[0])}<h3>{e(p_[1])}</h3><ul class="check">'
        + "".join(f'<li><span class="led {g}" aria-hidden="true"></span><span>{e(x)}</span><b>{e(st)}</b></li>' for x, st, g in p_[2]) + '</ul></div>'
        f'<div class="card t4">{tag(u_[0])}<h3>{e(u_[1])}</h3><div class="mslots">'
        f'<div class="mslot"><span class="lbl">{e(t["slot"])} A</span><b>{e(u_[2][0])}</b></div>'
        f'<div class="mslot on"><span class="lbl">{e(t["slot"])} B</span><b>{e(u_[2][1])}</b></div></div><p>{e(u_[3])}</p></div>'
        f'<div class="card t3">{tag(tr_[0])}<h3>{e(tr_[1])}</h3><span class="tape">{e(tr_[2])}</span><p>{e(tr_[3])}</p></div>'
        f'<div class="card t12 strip">{tag(d_[0])}<h3>{e(d_[1])}</h3><p>{e(d_[2])}</p></div>'
    )

    # Update demo. The markup is the end state of "it starts", so it reads right without script.
    (s1h, s1p), (s2h, s2p) = t["upd_steps"]
    okh, okp = t["upd_end_ok"]
    fh, fp = t["upd_end_fail"]
    st = lambda cls, text: f'<span class="st {cls}">{e(text)}</span>'
    upd = f"""<div class="upd" data-upd data-stage="3" data-outcome="ok">
<div class="upd-ctl">
<ol class="upd-steps">
<li data-s="1"><span class="num" aria-hidden="true">1</span><div><h3>{e(s1h)}</h3><p>{e(s1p)}</p></div></li>
<li data-s="2"><span class="num" aria-hidden="true">2</span><div><h3>{e(s2h)}</h3><p>{e(s2p)}</p></div></li>
<li data-s="3"><span class="num" aria-hidden="true">3</span><div class="end ok"><h3>{e(okh)}</h3><p>{e(okp)}</p></div><div class="end fail"><h3>{e(fh)}</h3><p>{e(fp)}</p></div></li>
</ol>
<div class="upd-btns">
<div class="seg out" role="group" aria-label="{e(t['upd_out_label'])}"><button type="button" data-out="ok" aria-pressed="true">{icon("check", 16)}{e(t['upd_ok'])}</button><button type="button" data-out="fail" aria-pressed="false">{icon("x", 16)}{e(t['upd_fail'])}</button></div>
<button type="button" class="btn sec small" data-replay>{icon("replay", 18)}{e(t['upd_replay'])}</button>
</div>
</div>
<div class="upd-vis">
<div class="slots" aria-hidden="true">
<div class="boot"><span>{e(t['s_boot'])}</span>{icon("arrow", 16)}</div>
<div class="slot a"><span class="lbl">{e(t['slot'])} A</span><span class="ver">0.2.0</span><span class="state"><i class="led"></i>{st("s0 s1 s2", t['s_running'])}{st("ok", t['s_kept'])}{st("fail", t['s_back'])}</span></div>
<div class="slot b"><i class="fill"></i><span class="lbl">{e(t['slot'])} B</span><span class="ver">0.3.0</span><span class="state"><i class="led"></i>{st("s0", t['s_empty'])}{st("s1", t['s_writing'])}{st("s2", t['s_trial'])}{st("ok", t['s_running'])}{st("fail", t['s_failed'])}</span></div>
</div>
<div class="upd-screen">
{plate(f'<img class="shot v1" src="{shot("updateverifying")}" width="456" height="180" alt="{e(t["shot_verifying"])}" loading="lazy"><img class="shot v2" src="{shot("updaterestarting")}" width="456" height="180" alt="{e(t["shot_restarting"])}" loading="lazy"><img class="shot v3" src="{shot("main")}" width="456" height="180" alt="{e(t["shot_main"])}" loading="lazy">')}
<div class="webnote" role="note"><span class="lbl">{e(t['web_where'])}</span><p>{icon("warn", 18)}<span>{e(t['web_msg'])}</span></p></div>
</div>
</div>
</div>"""

    # Who it talks to.
    yes = "".join(f'<li><div><b>{e(h)}</b><span>{e(p)}</span></div><i class="wire" aria-hidden="true"></i></li>' for h, p in t["yes"])
    no = "".join(f'<li style="--i:{k}"><i class="wire" aria-hidden="true">{icon("x", 14)}</i><div><b><span class="x">{e(h)}</span></b><span>{e(p)}</span></div></li>' for k, (h, p) in enumerate(t["no"]))
    talk = f"""<div class="talk">
<div class="talk-col yes"><span class="lbl"><i class="led g" aria-hidden="true"></i>{e(t['talk_yes'])}</span><ul>{yes}</ul></div>
<div class="talk-dev" aria-hidden="true"><img src="{a}mark.svg" alt="" width="92" height="50"><b>{e(t['talk_dev'])}</b><span>{e(t['talk_dev2'])}</span></div>
<div class="talk-col no"><span class="lbl"><i class="led r" aria-hidden="true"></i>{e(t['talk_no'])}</span><ul>{no}</ul></div>
</div>"""

    # What we took out and what we kept.
    rep = "".join(f'<li style="--i:{k}"><s><span class="x">{e(old)}</span></s>{icon("arrow", 16, "to")}<b>{e(new)}</b></li>' for k, (old, new) in enumerate(t["rep"]))
    keep = "".join(f'<li><b>{e(n)}</b><span class="lic">{e(l)}</span></li>' for n, l in t["keep"])
    closed = "".join(f'<li><div><b>{e(n)}</b><span class="who">{e(w)}</span></div><p>{e(p)}</p></li>' for n, w, p in t["closed"])

    steps = "".join(
        f'<li><span class="num" aria-hidden="true">{k}</span><div><p>{e(p)}</p>'
        + (f'<pre class="cmd"><code>{e(cmd)}</code></pre>' if cmd else "")
        + (plate(f'<img class="shot" src="{shot("setupcode")}" width="456" height="180" alt="{e(t["shot_setup"])}" loading="lazy">', "small") if k == len(t["steps"]) else "")
        + "</div></li>"
        for k, (p, cmd) in enumerate(t["steps"], 1))
    faq = "".join(f'<div class="card"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in t["faq"])
    en_cur = "true" if lang == "en" else "false"
    pt_cur = "true" if lang == "pt" else "false"
    url = BRAND["site"] + ("" if lang == "en" else "pt/")
    return f"""<!doctype html>
<html lang="{t['html_lang']}" class="no-js">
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
<link rel="stylesheet" href="{a}site.css?v={ver('site.css')}">
<script>document.documentElement.className = "js";</script>
<script src="{a}site.js?v={ver('site.js')}" defer></script>
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="top">
<div class="wrap">
<a class="logo" href="#main"><img src="{a}mark.svg" alt="" width="46" height="25"><span>{e(N)}</span></a>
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
<figure class="unit tour" data-tour data-pause="{e(t['tour_pause'])}" data-play="{e(t['tour_play'])}">
{plate(tour_imgs, "stack")}
<div class="tour-bar">
<div class="tabs" role="tablist" aria-label="{e(t['tour_label'])}">{tour_tabs}</div>
<button type="button" class="tour-play" data-toggle aria-label="{e(t['tour_pause'])}">{icon("pause", 18, "i-pause")}{icon("play", 18, "i-play")}</button>
</div>
<figcaption class="tour-cap">{e(tour[0][2])}</figcaption>
</figure>
</section>

<section id="what" class="band">
<div class="wrap section">
<div class="head"><span class="lbl">{e(t['what_lbl'])}</span><h2>{e(t['what_h'])}</h2><p class="p">{e(t['what_p'])}</p></div>
<div class="kvm-wrap">{kvm}</div>
<ol class="grid three">{how}</ol>
</div>
</section>

<section id="features" class="wrap section">
<div class="head"><span class="lbl">{e(t['feat_lbl'])}</span><h2>{e(t['feat_h'])}</h2></div>
<div class="bento">{feats}</div>
</section>

<section id="updates" class="band">
<div class="wrap section">
<div class="head"><span class="lbl">{e(t['upd_lbl'])}</span><h2>{e(t['upd_h'])}</h2><p class="p">{e(t['upd_p'])}</p></div>
{upd}
</div>
</section>

<section id="privacy" class="wrap section">
<div class="head"><span class="lbl">{e(t['talk_lbl'])}</span><h2>{e(t['talk_h'])}</h2><p class="p">{e(t['talk_p'])}</p></div>
{talk}
</section>

<section id="open" class="band">
<div class="wrap section">
<div class="head"><span class="lbl">{e(t['open_lbl'])}</span><h2>{e(t['open_h'])}</h2><p class="p">{e(t['open_p'])}</p></div>
<div class="open">
<div class="card rep"><h3>{e(t['rep_h'])}</h3><p>{e(t['rep_note'])}</p><ul>{rep}</ul></div>
<div class="open-side">
<div class="card keep"><h3>{e(t['keep_h'])}</h3><ul>{keep}</ul></div>
<div class="card closed"><h3>{e(t['closed_h'])}</h3><ul>{closed}</ul><p class="note">{e(t['closed_note'])}</p></div>
</div>
</div>
</div>
</section>

<section id="thanks" class="wrap section">
<div class="card thanks">
<a class="thx-logo" href="https://pikvm.org"><img src="{a}pikvm-logo.svg" width="164" height="48" alt="PiKVM"></a>
<div class="thx-copy">
<span class="lbl">{e(t['thx_lbl'])}</span><h2>{e(t['thx_h'])}</h2><p class="p">{e(t['thx_p'])}</p>
<div class="btns">{thx}</div>
</div>
</div>
</section>

<section id="install" class="band">
<div class="wrap install">
<div class="copy">
<span class="lbl">{e(t['inst_lbl'])}</span><h2>{e(t['inst_h'])}</h2><p class="p">{e(t['inst_p'])}</p>
<div class="btns"><a class="btn pri" href="{t['guide']}">{e(t['inst_dl'])}</a><a class="btn sec" href="/install.sh">{e(t['inst_guide'])}</a></div>
<p class="back">{e(t['inst_back'])}</p>
</div>
<ol class="steps">{steps}</ol>
</div>
</section>

<section id="faq" class="wrap section">
<div class="head"><span class="lbl">{e(t['faq_lbl'])}</span><h2>{e(t['faq_h'])}</h2></div>
<div class="grid two">{faq}</div>
</section>

<section id="releases" class="band">
<div class="wrap section">
<div class="head"><span class="lbl">{e(t['rel_lbl'])}</span><h2>{e(t['rel_h'])}</h2><p class="p">{e(t['rel_p'])}</p></div>
<div class="rel" data-releases="{REPO.split('github.com/')[1]}" data-t="{e(json.dumps(t['rel_t'], ensure_ascii=False))}" aria-live="polite">
<p class="rel-wait">{e(t['rel_t']['wait'])}</p>
</div>
<p class="rel-foot"><a href="{REPO}/releases">{e(t['rel_all'])}</a> · {e(t['rel_from'])}</p>
</div>
</section>
</main>

<footer class="foot">
<div class="wrap">
<span class="name">{e(N)}</span>
<a href="docs/">{e(t['nav_docs'])}</a>
<a href="{REPO}">{e(t['f_source'])}</a>
<a href="{REPO}/releases">{e(t['f_releases'])}</a>
<a href="{REPO}/blob/main/LICENSE.md">{e(t['f_license'])}</a>
<a href="https://pikvm.org">{e(t['f_pikvm'])}</a>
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
