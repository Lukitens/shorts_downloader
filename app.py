from flask import Flask, render_template, request, send_file, jsonify, after_this_request, make_response, url_for
import yt_dlp
import os
import zipfile
import tempfile
import shutil
import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

## DICCIONARIO
TRANSLATIONS = {
    "es": {
        # UI Elements
        "title": "Descargar YouTube",
        "placeholder": "Pega el enlace del video o lista aquí...",
        "btn_check": "Verificar",
        "btn_download": "Descargar",
        "btn_add_queue": "Agregar a lista",
        "btn_download_zip": "Descargar ZIP",
        "fmt_video": "MP4 (Video)",
        "fmt_audio": "MP3 (Solo Audio)",
        "queue_title": "Cola de Descarga",
        "history_title": "Historial",
        "clear_history": "Borrar",
        "info_text": "Descarga directa a tu dispositivo sin registros.",
        "msg_success": "¡Descarga completada!",
        "preview_title": "Vista Previa",
        "playlist_found": "Lista detectada",
        "select_all": "Todo",
        "add_selected": "Agregar selección",
        
        # SEO META
        "meta_title": "Descargar Videos de YouTube 4K y MP3 Gratis | Sin Programas",
        "meta_desc": "La mejor herramienta online para descargar videos de YouTube en MP4 4K, 1080p y convertir a MP3 gratis. Rápido, seguro, ilimitado y funciona en móvil y PC.",
        
        # SEO CONTENT (Texto para Google)
        "seo_h1": "El Mejor Descargador de YouTube Online",
        "seo_p1": "Nuestra herramienta te permite descargar videos de YouTube gratis en la mejor calidad posible (hasta 4K y 8K). Convierte videos musicales a MP3 en segundos sin instalar software extraño.",
        "seo_feat_1": "🚀 Velocidad Ultra Rápida",
        "seo_feat_1_d": "Nuestros servidores procesan los videos instantáneamente para una descarga directa.",
        "seo_feat_2": "🔒 100% Seguro y Gratis",
        "seo_feat_2_d": "Sin virus, sin registros y sin límites de descarga diarios.",
        "seo_feat_3": "📱 Compatible con Todo",
        "seo_feat_3_d": "Funciona perfecto en Android, iPhone, Windows, Mac y Linux."
    },
    "en": {
        "title": "Download YouTube",
        "placeholder": "Paste video or playlist link here...",
        "btn_check": "Check Link",
        "btn_download": "Download",
        "btn_add_queue": "Add to queue",
        "btn_download_zip": "Download ZIP",
        "fmt_video": "MP4 (Video)",
        "fmt_audio": "MP3 (Audio Only)",
        "queue_title": "Download Queue",
        "history_title": "History",
        "clear_history": "Clear",
        "info_text": "Direct download to your device, no signup required.",
        "msg_success": "Download completed!",
        "preview_title": "Preview",
        "playlist_found": "Playlist detected",
        "select_all": "All",
        "add_selected": "Add selected",

        # SEO META
        "meta_title": "Download YouTube Videos 4K & MP3 Free | Online Tool",
        "meta_desc": "Best online tool to download YouTube videos in MP4 4K, 1080p and convert to MP3 for free. Fast, secure, unlimited, works on Mobile and PC.",

        # SEO CONTENT
        "seo_h1": "Best Free Online YouTube Downloader",
        "seo_p1": "Our tool allows you to download YouTube videos for free in the highest quality possible (up to 4K & 8K). Convert music videos to MP3 in seconds without installing software.",
        "seo_feat_1": "🚀 Ultra Fast Speed",
        "seo_feat_1_d": "Our servers process videos instantly for direct downloading.",
        "seo_feat_2": "🔒 100% Safe & Free",
        "seo_feat_2_d": "No viruses, no registration, and no daily download limits.",
        "seo_feat_3": "📱 Compatible Everywhere",
        "seo_feat_3_d": "Works perfectly on Android, iPhone, Windows, Mac, and Linux."
    },
    "pt": {
        "title": "Baixar do YouTube",
        "placeholder": "Cole o link do vídeo ou playlist...",
        "btn_check": "Verificar",
        "btn_download": "Baixar",
        "btn_add_queue": "Adicionar à fila",
        "btn_download_zip": "Baixar ZIP",
        "fmt_video": "MP4 (Vídeo)",
        "fmt_audio": "MP3 (Áudio)",
        "queue_title": "Fila de Download",
        "history_title": "Histórico",
        "clear_history": "Limpar",
        "info_text": "Download direto para seu dispositivo, sem cadastro.",
        "msg_success": "Concluído!",
        "preview_title": "Pré-visualização",
        "playlist_found": "Playlist detectada",
        "select_all": "Tudo",
        "add_selected": "Adicionar seleção",

        # SEO META
        "meta_title": "Baixar Vídeos do YouTube 4K e MP3 Grátis | Ferramenta Online",
        "meta_desc": "Melhor ferramenta online para baixar vídeos do YouTube em MP4 4K, 1080p e converter para MP3 grátis. Rápido, seguro e funciona no celular e PC.",

        # SEO CONTENT
        "seo_h1": "O Melhor Baixador de YouTube Online",
        "seo_p1": "Nossa ferramenta permite baixar vídeos do YouTube grátis na melhor qualidade possível. Converta vídeos de música para MP3 em segundos sem instalar programas.",
        "seo_feat_1": "🚀 Velocidade Ultra Rápida",
        "seo_feat_1_d": "Nossos servidores processam os vídeos instantaneamente.",
        "seo_feat_2": "🔒 100% Seguro e Grátis",
        "seo_feat_2_d": "Sem vírus, sem cadastro e sem limites diários.",
        "seo_feat_3": "📱 Compatível com Tudo",
        "seo_feat_3_d": "Funciona perfeitamente no Android, iPhone, Windows, Mac e Linux."
    },
    "fr": {
        "title": "Télécharger YouTube",
        "placeholder": "Collez le lien vidéo ou playlist...",
        "btn_check": "Vérifier",
        "btn_download": "Télécharger",
        "btn_add_queue": "Ajouter",
        "btn_download_zip": "Télécharger ZIP",
        "fmt_video": "MP4 (Vidéo)",
        "fmt_audio": "MP3 (Audio)",
        "queue_title": "File d'attente",
        "history_title": "Historique",
        "clear_history": "Effacer",
        "info_text": "Téléchargement direct sur votre appareil.",
        "msg_success": "Terminé!",
        "preview_title": "Aperçu",
        "playlist_found": "Playlist détectée",
        "select_all": "Tout",
        "add_selected": "Ajouter",

        # SEO META
        "meta_title": "Télécharger Vidéos YouTube 4K & MP3 Gratuit | En Ligne",
        "meta_desc": "Meilleur outil pour télécharger des vidéos YouTube en MP4 4K et convertir en MP3 gratuitement. Rapide, sécurisé et fonctionne sur mobile et PC.",

        # SEO CONTENT
        "seo_h1": "Meilleur Téléchargeur YouTube Gratuit",
        "seo_p1": "Notre outil vous permet de télécharger gratuitement des vidéos YouTube dans la meilleure qualité possible. Convertissez en MP3 en quelques secondes.",
        "seo_feat_1": "🚀 Vitesse Ultra Rapide",
        "seo_feat_1_d": "Nos serveurs traitent les vidéos instantanément.",
        "seo_feat_2": "🔒 100% Sûr et Gratuit",
        "seo_feat_2_d": "Pas de virus, pas d'inscription et illimité.",
        "seo_feat_3": "📱 Compatible Partout",
        "seo_feat_3_d": "Fonctionne sur Android, iPhone, Windows, Mac et Linux."
    }
}

def procesar_descarga(url, formato, calidad, carpeta_destino):
    opciones = {
        "outtmpl": f"{carpeta_destino}/%(title)s.%(ext)s",
        "noplaylist": True,
        "quiet": True,
        "writethumbnail": False,
        "restrictfilenames": True, 
    }

    # FORMATOS
    if formato == "mp4":
        # === ACTUALIZACIÓN: SOPORTE 2K y 4K ===
        altura_map = {
            "360p": "360",
            "480p": "480",
            "720p": "720",
            "1080p": "1080",
            "2k": "1440", # Soporte QHD
            "4k": "2160"  # Soporte 4K UHD
        }
        altura = altura_map.get(calidad, "720")
        
        opciones.update({
            "format": f"bestvideo[height<={altura}][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "merge_output_format": "mp4",
        })
        
    else: # MP3
        opciones.update({
            "format": "bestaudio/best",
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": calidad},
                {"key": "FFmpegMetadata"},
            ],
        })

    with yt_dlp.YoutubeDL(opciones) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        
        if formato == "mp3":
            pre, _ = os.path.splitext(filename)
            filename = pre + ".mp3"
            
        clean_title = os.path.basename(filename)
        return filename, clean_title

# --- RUTAS ---

@app.route("/")
def index_default(): return index("es")

@app.route("/<lang>")
def index(lang):
    lang_code = lang if lang in TRANSLATIONS else "es"
    # Canonical URL logic (Evita contenido duplicado en SEO)
    base_url = request.url_root.rstrip('/')
    canonical_url = f"{base_url}/{lang_code}"
    
    return render_template(
        "index.html", 
        t=TRANSLATIONS[lang_code], 
        lang=lang_code,
        canonical=canonical_url,
        base_url=base_url
    )

@app.route("/info", methods=["POST"])
def obtener_info():
    url = request.form.get("url", "").strip()
    if not url: return jsonify({"success": False, "message": "URL vacía"}), 400

    try:
        with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True}) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if 'entries' in info:
                videos = []
                for entry in info['entries']:
                    if entry.get('title'):
                        videos.append({
                            "title": entry.get('title'),
                            "url": entry.get('url'),
                            "duration": entry.get('duration_string', '?')
                        })
                
                return jsonify({
                    "success": True,
                    "is_playlist": True,
                    "title": info.get('title', 'Playlist'),
                    "videos": videos[:50]
                })
            else:
                return jsonify({
                    "success": True,
                    "is_playlist": False,
                    "title": info.get("title"),
                    "thumbnail": info.get("thumbnail"),
                    "duration": info.get("duration_string"),
                    "views": info.get("view_count")
                })

    except Exception as e:
        return jsonify({"success": False, "message": "URL inválida"}), 400

@app.route("/descargar", methods=["POST"])
def descargar():
    url = request.form.get("url")
    formato = request.form.get("formato")
    calidad = request.form.get("calidad")

    temp_dir = tempfile.mkdtemp()

    try:
        archivo, nombre_archivo = procesar_descarga(url, formato, calidad, temp_dir)
        
        @after_this_request
        def cleanup(response):
            try: shutil.rmtree(temp_dir)
            except: pass
            return response

        return send_file(
            archivo, 
            as_attachment=True, 
            download_name=nombre_archivo
        )

    except Exception as e:
        try: shutil.rmtree(temp_dir)
        except: pass
        print(f"ERROR DOWNLOAD: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/descargar_zip", methods=["POST"])
def descargar_zip():
    data = request.get_json()
    videos = data.get("videos", [])
    
    if not videos: return jsonify({"success": False, "message": "Lista vacía"}), 400

    temp_dir = tempfile.mkdtemp()
    
    try:
        archivos_ok = []
        for v in videos:
            try:
                ruta, _ = procesar_descarga(
                    v['url'], v['formato'], v['calidad'], temp_dir
                )
                archivos_ok.append(ruta)
            except Exception as e:
                print(f"Error en {v['url']}: {e}")
                continue

        if not archivos_ok:
            shutil.rmtree(temp_dir)
            return jsonify({"success": False, "message": "Fallaron todas las descargas"}), 500

        zip_path = os.path.join(temp_dir, "videos.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for archivo in archivos_ok:
                zipf.write(archivo, os.path.basename(archivo))

        @after_this_request
        def cleanup(response):
            try: shutil.rmtree(temp_dir)
            except: pass
            return response

        return send_file(zip_path, as_attachment=True, download_name="pack_videos.zip")

    except Exception as e:
        try: shutil.rmtree(temp_dir)
        except: pass
        return jsonify({"success": False, "message": str(e)}), 500

# === RUTAS SEO TÉCNICO ===

@app.route('/robots.txt')
def robots():
    """Indica a Google qué puede indexar"""
    r = make_response(f"User-agent: *\nAllow: /\nSitemap: {request.url_root}sitemap.xml")
    r.headers["Content-Type"] = "text/plain"
    return r

@app.route('/sitemap.xml')
def sitemap():
    """Mapa del sitio para ayudar a Google a descubrir los idiomas"""
    # Genera XML dinámico
    today = datetime.date.today().isoformat()
    xml = '<?xml version="1.0" encoding="UTF-8"?>'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    
    for lang in TRANSLATIONS.keys():
        xml += '<url>'
        xml += f'<loc>{request.url_root}{lang}</loc>'
        xml += f'<lastmod>{today}</lastmod>'
        xml += '<changefreq>daily</changefreq>'
        xml += '<priority>1.0</priority>'
        xml += '</url>'
        
    xml += '</urlset>'
    r = make_response(xml)
    r.headers["Content-Type"] = "application/xml"
    return r

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)