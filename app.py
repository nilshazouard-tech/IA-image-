import argparse

import folium
import gradio as gr

from photo_detect.exif_reader import read_exif
from photo_detect.geocode import reverse_geocode

_geolocator = None
_analyzer = None


def get_geolocator():
    global _geolocator
    if _geolocator is None:
        from photo_detect.geolocator import Geolocator

        _geolocator = Geolocator()
    return _geolocator


def get_analyzer():
    global _analyzer
    if _analyzer is None:
        from photo_detect.content_analyzer import ContentAnalyzer

        _analyzer = ContentAnalyzer()
    return _analyzer


def build_map_html(lat, lon, label):
    location_map = folium.Map(
        location=[lat, lon],
        zoom_start=13,
        tiles="Esri WorldStreetMap",
        attr="Tiles © Esri",
    )
    folium.Marker([lat, lon], popup=label).add_to(location_map)
    return location_map._repr_html_()


def format_settings(settings):
    if not settings:
        return ""
    rows = []
    labels = {"iso": "ISO", "f_number": "Ouverture", "exposure": "Exposition", "focal_length": "Focale"}
    for key, label in labels.items():
        value = settings.get(key)
        if value:
            rows.append(f"**{label} :** {value}")
    return " · ".join(rows)


def analyze(image_path, use_ai=True):
    if not image_path:
        return "📸 **Glisse une photo pour commencer.**", ""

    lines = ["## 📄 Résultats", ""]
    map_html = ""

    exif = read_exif(image_path)

    if exif:
        if exif.get("date"):
            lines.append(f"📅 **Date :** `{exif['date']}`")
        if exif.get("camera"):
            lines.append(f"📷 **Appareil :** {exif['camera']}")
        extra = format_settings(exif.get("settings"))
        if extra:
            lines.append(f"⚙️ {extra}")

        if exif.get("gps"):
            lat, lon = exif["gps"]
            lines.append(f"📍 **Position exacte (EXIF GPS) :** `{lat:.5f}, {lon:.5f}`")
            try:
                address = reverse_geocode(lat, lon)
                if address.get("summary"):
                    lines.append(f"🗺️ **Adresse :** {address['summary']}")
            except Exception as error:
                lines.append(f"🗺️ *Adresse indisponible ({error})*")
            lines.append("")
            lines.append("**Confiance : 🟢 élevée** (coordonnées enregistrées par l'appareil)")
            map_html = build_map_html(lat, lon, image_path)
            return "\n".join(lines), map_html

    if not exif:
        lines.append("⚠️ **Aucune métadonnée EXIF** (typique d'une photo passée par WhatsApp, Instagram, Telegram ou un screenshot).")
        lines.append("")

    if use_ai:
        try:
            lines.append("🤖 *Analyse IA en cours… (peut prendre 2 à 5 min au premier lancement)*")
            predictions = get_geolocator().predict(image_path, top_k=5)
            lines.append("## 🌍 Lieu estimé par l'IA (GeoCLIP)")
            lines.append("")
            lines.append("| # | Latitude | Longitude | Probabilité |")
            lines.append("|---|---|---|---|")
            for i, p in enumerate(predictions, 1):
                lines.append(
                    f"| {i} | {p['latitude']:.3f} | {p['longitude']:.3f} | {p['confidence']*100:.2f} % |"
                )
            lines.append("")
            best = predictions[0]
            total_top5 = sum(p["confidence"] for p in predictions) or 1.0
            relative = best["confidence"] / total_top5
            if relative > 0.6:
                tag = "🟢 forte"
            elif relative > 0.3:
                tag = "🟡 moyenne"
            else:
                tag = "🔴 faible"
            lines.append(
                f"**Confiance : {tag} ({relative*100:.0f} % du poids des 5 meilleures)** · la probabilité brute "
                f"({best['confidence']*100:.2f} %) se répartit entre ~500 000 positions candidates : "
                f"1 à 3 % est déjà très au-dessus du hasard (0,0002 %)."
            )
            try:
                address = reverse_geocode(best["latitude"], best["longitude"])
                if address.get("summary"):
                    lines.append(f"🗺️ **Zone la plus probable :** {address['summary']}")
            except Exception:
                pass
            map_html = build_map_html(best["latitude"], best["longitude"], "Prédiction IA")

            try:
                content = get_analyzer().analyze(image_path)
                lines.append("")
                lines.append("## 🏷️ Indices visuels (CLIP)")
                scene = ", ".join(label for label, _ in content["scene"])
                saison, score_saison = content["saison"]
                moment, score_moment = content["moment_journee"]
                lines.append(f"- **Scène :** {scene}")
                lines.append(f"- **Saison :** {saison} ({score_saison:.0%})")
                lines.append(f"- **Moment de la journée :** {moment} ({score_moment:.0%})")
                if not exif or not exif.get("date"):
                    lines.append(f"- 💡 *Combinés, ces indices donnent une idée de la période sans métadonnées.*")
            except Exception as error:
                lines.append(f"\n*Analyse CLIP indisponible : {error}*")
        except Exception as error:
            lines.append(f"❌ **Erreur IA :** {error}")
            lines.append("")
            lines.append("*Relance avec l'IA décochée pour l'analyse EXIF seule.*")
    else:
        lines.append("ℹ️ *Analyse IA désactivée : coche « Utiliser l'IA » pour estimer le lieu depuis les pixels.*")

    return "\n".join(lines), map_html


CUSTOM_CSS = """
.gradio-container {max-width: 1000px !important; margin: 0 auto !important;}
header {display: none !important;}
footer {display: none !important;}
#hero {text-align: center; padding: 8px 0 4px;}
#hero h1 {
    background: linear-gradient(90deg, #5b8cff, #8f6bff);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
#hero p {opacity: .75; font-size: 1rem;}
"""


GRADIO_MAJOR = int(gr.__version__.split(".")[0])


def build():
    blocks_kwargs = {"title": "Photo Detect IA"}
    if GRADIO_MAJOR < 6:
        blocks_kwargs["theme"] = gr.themes.Soft()
        blocks_kwargs["css"] = CUSTOM_CSS
    with gr.Blocks(**blocks_kwargs) as demo:
        gr.Markdown(
            "# 📸 Photo Detect IA\n"
            "Glisse une photo : je te dis **quand** elle a été prise (EXIF) et **où**"
            " (GPS exact, ou estimation IA à partir des pixels).",
            elem_id="hero",
        )
        with gr.Row():
            with gr.Column(scale=1):
                image_input = gr.Image(type="filepath", label="Ta photo", height=300)
                use_ai = gr.Checkbox(value=True, label="Utiliser l'IA si pas de GPS (plus lent au premier lancement)")
                analyze_btn = gr.Button("🔍 Analyser", variant="primary", size="lg")
            with gr.Column(scale=1):
                results = gr.Markdown("Les résultats apparaîtront ici.")
        with gr.Row():
            map_view = gr.HTML(label="Carte")
        gr.Markdown(
            "⚠️ *Utilisation responsable : vérification d'informations et analyse de tes propres photos."
            " Ne localise pas des personnes à leur insu.*",
        )
        analyze_btn.click(analyze, inputs=[image_input, use_ai], outputs=[results, map_view])
    return demo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Interface Photo Detect IA")
    parser.add_argument("--share", action="store_true", help="lien public (utile sur Colab)")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()

    demo = build()
    launch_kwargs = {}
    if GRADIO_MAJOR >= 6:
        launch_kwargs["theme"] = gr.themes.Soft()
        launch_kwargs["css"] = CUSTOM_CSS
    demo.launch(share=args.share, server_port=args.port, **launch_kwargs)
