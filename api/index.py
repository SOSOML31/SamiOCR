from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import io
import logging

# ✅ Import relatifs pour exécution en tant que module
from .ocr_engine import extract_text
from .database import get_info_by_plaque
from .models import create_table

app = Flask(__name__)
CORS(app)
create_table()

logging.basicConfig(level=logging.INFO)

@app.route('/ocr', methods=['POST'])
def ocr():
    try:
        if 'image' not in request.files:
            logging.warning("Aucune image reçue")
            return jsonify({'error': 'Aucun fichier image reçu'}), 400

        image_file = request.files['image']
        image_bytes = image_file.read()
        image = Image.open(io.BytesIO(image_bytes))

        informationOCR = extract_text(image_bytes).replace(" ", "").upper()
        logging.info(f"Texte extrait : {informationOCR}")

        info = get_info_by_plaque(informationOCR)
        if info:
            response = {
                'text': informationOCR,
                'statut': 'Autorisé',
                'proprietaire': info[0]
            }
            logging.info(f"✅ Plaque '{informationOCR}' reconnue : Autorisé ({info[0]})")
        else:
            response = {
                'text': informationOCR,
                'statut': 'Non autorisé',
                'message': 'Plaque inconnue'
            }
            logging.info(f" Plaque '{informationOCR}' non reconnue : Interdit")

        logging.info(f"Réponse envoyée : {response}")
        return jsonify(response)

    except Exception as e:
        logging.error(f"Erreur OCR : {str(e)}")
        return jsonify({'error': 'Erreur interne'}), 500

# 👇 Handler requis par Vercel pour exécuter Flask en mode serverless
def handler(environ, start_response):
    return app(environ, start_response)
