from flask import Flask, request, render_template, jsonify, send_file
from PIL import Image
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import json
import os
import base64
import io
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, HRFlowable
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# ─────────────────────────────────────────────
# Professional Product Recommendations
# (Dermatologist-recommended brands)
# ─────────────────────────────────────────────
product_recommendations = {
    "Oily": [
        {
            "name": "CeraVe Foaming Facial Cleanser",
            "brand": "CeraVe",
            "type": "Cleanser",
            "why": "Removes excess oil without disrupting the skin barrier. Recommended by dermatologists worldwide.",
            "badge": "Dermatologist Recommended"
        },
        {
            "name": "Neutrogena Hydro Boost Water Gel",
            "brand": "Neutrogena",
            "type": "Moisturizer",
            "why": "Oil-free, non-comedogenic formula that hydrates without clogging pores.",
            "badge": "Non-Comedogenic"
        },
        {
            "name": "La Roche-Posay Effaclar Duo",
            "brand": "La Roche-Posay",
            "type": "Treatment",
            "why": "Targets acne and excess sebum. Clinically tested for oily and acne-prone skin.",
            "badge": "Clinically Tested"
        },
        {
            "name": "The Ordinary Niacinamide 10% + Zinc 1%",
            "brand": "The Ordinary",
            "type": "Serum",
            "why": "Controls sebum production and minimizes pores. Widely endorsed by skincare professionals.",
            "badge": "Professional Grade"
        },
        {
            "name": "Innisfree Jeju Volcanic Pore Clay Mask",
            "brand": "Innisfree",
            "type": "Mask",
            "why": "Deep-cleans pores and absorbs excess oil using volcanic clusters.",
            "badge": "Best Seller"
        }
    ],
    "Dry": [
        {
            "name": "CeraVe Moisturizing Cream",
            "brand": "CeraVe",
            "type": "Moisturizer",
            "why": "Rich in ceramides and hyaluronic acid. Restores the skin barrier. Dermatologist #1 recommended.",
            "badge": "Dermatologist #1 Pick"
        },
        {
            "name": "La Roche-Posay Toleriane Hydrating Cleanser",
            "brand": "La Roche-Posay",
            "type": "Cleanser",
            "why": "Soap-free, gentle formula that retains moisture while cleansing.",
            "badge": "Sensitive Skin Safe"
        },
        {
            "name": "The Ordinary Hyaluronic Acid 2% + B5",
            "brand": "The Ordinary",
            "type": "Serum",
            "why": "Multi-depth hydration with hyaluronic acid and pro-vitamin B5.",
            "badge": "Hydration Expert"
        },
        {
            "name": "Neutrogena Hydro Boost Hydrating Serum",
            "brand": "Neutrogena",
            "type": "Serum",
            "why": "Hyaluronic acid serum that replenishes and locks in moisture all day.",
            "badge": "Clinically Proven"
        },
        {
            "name": "Cetaphil Rich Hydrating Night Cream",
            "brand": "Cetaphil",
            "type": "Night Cream",
            "why": "Deeply nourishes dry skin overnight. Gentle enough for sensitive skin too.",
            "badge": "Dermatologist Approved"
        }
    ],
    "Normal": [
        {
            "name": "Cetaphil Gentle Skin Cleanser",
            "brand": "Cetaphil",
            "type": "Cleanser",
            "why": "Balanced, gentle cleanser suitable for maintaining healthy normal skin.",
            "badge": "Dermatologist Approved"
        },
        {
            "name": "Neutrogena Ultra Sheer Dry-Touch Sunscreen SPF 55",
            "brand": "Neutrogena",
            "type": "Sunscreen",
            "why": "Lightweight, broad-spectrum protection recommended by dermatologists daily.",
            "badge": "AAD Recommended"
        },
        {
            "name": "The Ordinary Vitamin C Suspension 23%",
            "brand": "The Ordinary",
            "type": "Serum",
            "why": "Brightens and protects skin with high-potency Vitamin C.",
            "badge": "Antioxidant Power"
        },
        {
            "name": "CeraVe AM Facial Moisturizing Lotion",
            "brand": "CeraVe",
            "type": "Moisturizer",
            "why": "Lightweight daily moisturizer with SPF 30 and ceramides for skin health.",
            "badge": "Daily Essential"
        },
        {
            "name": "La Roche-Posay Anthelios Melt-In Milk Sunscreen",
            "brand": "La Roche-Posay",
            "type": "Sunscreen",
            "why": "Top-rated broad spectrum sunscreen for daily skin protection.",
            "badge": "Clinically Tested"
        }
    ],
    "Combination": [
        {
            "name": "La Roche-Posay Effaclar Purifying Foaming Gel",
            "brand": "La Roche-Posay",
            "type": "Cleanser",
            "why": "Balances oily T-zone while being gentle on dry areas.",
            "badge": "Zone-Balancing"
        },
        {
            "name": "Neutrogena Oil-Free Moisture",
            "brand": "Neutrogena",
            "type": "Moisturizer",
            "why": "Lightweight, oil-free hydration ideal for combination skin types.",
            "badge": "Oil-Free Formula"
        },
        {
            "name": "The Ordinary AHA 30% + BHA 2% Peeling Solution",
            "brand": "The Ordinary",
            "type": "Exfoliant",
            "why": "Chemical exfoliant that addresses both oily and dry patches effectively.",
            "badge": "Professional Exfoliant"
        },
        {
            "name": "CeraVe Hydrating Toner",
            "brand": "CeraVe",
            "type": "Toner",
            "why": "Balances skin pH with ceramides and hyaluronic acid post-cleanse.",
            "badge": "Dermatologist Recommended"
        },
        {
            "name": "Innisfree Green Tea Seed Serum",
            "brand": "Innisfree",
            "type": "Serum",
            "why": "Antioxidant-rich serum that hydrates dry zones without overloading oily areas.",
            "badge": "Cult Favorite"
        }
    ]
}

# ─────────────────────────────────────────────
# Skin Tips (Do's and Don'ts)
# ─────────────────────────────────────────────
skin_tips = {
    "Oily": {
        "description": "Oily skin produces excess sebum, leading to shine, enlarged pores, and acne-prone skin. Proper cleansing and oil-control are key.",
        "dos": [
            "Cleanse twice daily with a gentle foaming cleanser",
            "Use oil-free, non-comedogenic moisturizers",
            "Apply clay masks 1–2 times per week",
            "Use blotting papers to control shine throughout the day",
            "Wear lightweight, broad-spectrum SPF daily"
        ],
        "donts": [
            "Don't skip moisturizer — it can trigger more oil production",
            "Avoid heavy, oil-based creams and makeup",
            "Don't over-wash your face (more than 2x/day)",
            "Avoid alcohol-heavy toners that strip skin",
            "Don't pick or pop pimples"
        ],
        "routine": {
            "morning": ["Foaming Cleanser", "Niacinamide Serum", "Oil-Free Moisturizer", "SPF 30+"],
            "night": ["Foaming Cleanser", "BHA Exfoliant (2–3x/week)", "Light Gel Moisturizer"]
        }
    },
    "Dry": {
        "description": "Dry skin lacks sufficient moisture and natural oils, causing flakiness, tightness, and dullness. Deep hydration and barrier repair are essential.",
        "dos": [
            "Use a rich, cream-based moisturizer twice daily",
            "Apply moisturizer immediately after washing (within 60 seconds)",
            "Use a gentle, soap-free cream cleanser",
            "Drink plenty of water and eat omega-3 rich foods",
            "Use a humidifier in dry environments"
        ],
        "donts": [
            "Avoid hot water when washing your face",
            "Don't use alcohol-based products or astringents",
            "Avoid physical scrubs that can cause microtears",
            "Don't use foaming or gel cleansers",
            "Avoid long, hot showers"
        ],
        "routine": {
            "morning": ["Cream Cleanser", "Hyaluronic Acid Serum", "Rich Moisturizer", "SPF 30+"],
            "night": ["Cream Cleanser", "Hydrating Serum", "Night Cream / Facial Oil"]
        }
    },
    "Normal": {
        "description": "Normal skin has a balanced moisture level, minimal imperfections, and fine pores. Focus on maintaining this balance and protecting from environmental damage.",
        "dos": [
            "Maintain a consistent cleanse-tone-moisturize routine",
            "Apply SPF every morning without fail",
            "Use a Vitamin C serum for antioxidant protection",
            "Exfoliate gently 1–2 times per week",
            "Stay hydrated and eat a balanced diet"
        ],
        "donts": [
            "Don't neglect sunscreen even on cloudy days",
            "Avoid over-exfoliating which can disrupt skin balance",
            "Don't use overly harsh or stripping products",
            "Avoid sleeping with makeup on",
            "Don't ignore early signs of skin changes"
        ],
        "routine": {
            "morning": ["Gentle Cleanser", "Vitamin C Serum", "Light Moisturizer", "SPF 30+"],
            "night": ["Gentle Cleanser", "Retinol Serum (2–3x/week)", "Moisturizer"]
        }
    },
    "Combination": {
        "description": "Combination skin has an oily T-zone (forehead, nose, chin) with normal or dry cheeks. Balancing both zones requires targeted, zone-specific care.",
        "dos": [
            "Use a gentle, balanced cleanser for overall cleansing",
            "Apply lighter moisturizer on T-zone, richer on dry areas",
            "Use blotting papers on oily zones during the day",
            "Exfoliate with mild chemical exfoliants weekly",
            "Use separate treatments for different zones if needed"
        ],
        "donts": [
            "Don't use heavy creams all over your face",
            "Avoid stripping cleansers that over-dry cheeks",
            "Don't use overly drying acne treatments on dry zones",
            "Avoid thick, pore-clogging sunscreens on the T-zone",
            "Don't skip moisturizer on dry patches"
        ],
        "routine": {
            "morning": ["Balancing Cleanser", "Light Gel Moisturizer", "SPF 30+"],
            "night": ["Balancing Cleanser", "AHA/BHA Toner (T-zone)", "Zone-targeted Moisturizers"]
        }
    }
}

# ─────────────────────────────────────────────
# Flask App
# ─────────────────────────────────────────────
app = Flask(__name__)

HISTORY_FILE = "history.json"
HISTORY_IMAGES_DIR = "static/history_images"
os.makedirs(HISTORY_IMAGES_DIR, exist_ok=True)

model = load_model("model/skin_model.keras")
CLASS_NAMES = ["Oily", "Dry", "Normal", "Combination"]

# ─────────────────────────────────────────────
# History helpers
# ─────────────────────────────────────────────
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)

def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

# ─────────────────────────────────────────────
# Image preprocessing
# ─────────────────────────────────────────────
def prepare_image(img_file):
    try:
        img = Image.open(img_file).convert("RGB").resize((224, 224))
        img_array = preprocess_input(np.array(img))
        return np.expand_dims(img_array, axis=0), img
    except Exception as e:
        print("Image preprocessing error:", e)
        return None, None

# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    image_file = request.files.get("image")
    if image_file is None:
        return jsonify({"error": "No image uploaded"}), 400

    img_array, pil_img = prepare_image(image_file)
    if img_array is None:
        return jsonify({"error": "Failed to process image"}), 400

    try:
        prediction = model.predict(img_array)[0]
        class_index = int(np.argmax(prediction))
        skin_type = CLASS_NAMES[class_index]
        confidence_scores = {CLASS_NAMES[i]: round(float(prediction[i]) * 100, 1) for i in range(4)}

        # Save history image
        entry_id = str(uuid.uuid4())
        img_filename = f"{entry_id}.jpg"
        img_path = os.path.join(HISTORY_IMAGES_DIR, img_filename)
        pil_img_resized = pil_img.resize((300, 300))
        pil_img_resized.save(img_path, "JPEG")

        # Save to history
        entry = {
            "id": entry_id,
            "skin_type": skin_type,
            "confidence": confidence_scores,
            "timestamp": datetime.now().strftime("%B %d, %Y — %I:%M %p"),
            "image_path": f"history_images/{img_filename}"
        }
        history = load_history()
        history.insert(0, entry)
        save_history(history)

        return jsonify({
            "id": entry_id,
            "skin_type": skin_type,
            "confidence": confidence_scores,
            "products": product_recommendations[skin_type],
            "tips": skin_tips[skin_type],
            "timestamp": entry["timestamp"]
        })

    except Exception as e:
        print("Prediction error:", e)
        return jsonify({"error": "Prediction failed"}), 500

@app.route("/history", methods=["GET"])
def get_history():
    return jsonify(load_history())

@app.route("/history/<entry_id>", methods=["DELETE"])
def delete_history(entry_id):
    history = load_history()
    entry = next((e for e in history if e["id"] == entry_id), None)
    if entry:
        img_path = os.path.join("static", entry["image_path"])
        if os.path.exists(img_path):
            os.remove(img_path)
        history = [e for e in history if e["id"] != entry_id]
        save_history(history)
        return jsonify({"success": True})
    return jsonify({"error": "Not found"}), 404

@app.route("/report/<entry_id>", methods=["GET"])
def download_report(entry_id):
    history = load_history()
    entry = next((e for e in history if e["id"] == entry_id), None)
    if not entry:
        return jsonify({"error": "Entry not found"}), 404

    skin_type = entry["skin_type"]
    tips = skin_tips[skin_type]
    products = product_recommendations[skin_type]

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=50, leftMargin=50,
                            topMargin=50, bottomMargin=50)

    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle("title", fontSize=26, textColor=colors.HexColor("#ff4d6d"),
                                  alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=4)
    sub_style = ParagraphStyle("sub", fontSize=11, textColor=colors.HexColor("#888888"),
                                alignment=TA_CENTER, spaceAfter=20)
    section_style = ParagraphStyle("section", fontSize=14, textColor=colors.HexColor("#ff4d6d"),
                                    fontName="Helvetica-Bold", spaceBefore=16, spaceAfter=8)
    body_style = ParagraphStyle("body", fontSize=10, textColor=colors.HexColor("#444444"),
                                 leading=16, spaceAfter=4)
    badge_style = ParagraphStyle("badge", fontSize=9, textColor=colors.HexColor("#00aa66"),
                                  fontName="Helvetica-Bold")

    story.append(Paragraph("SkinSense AI", title_style))
    story.append(Paragraph("Professional Skin Analysis Report", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#ffcad4")))
    story.append(Spacer(1, 12))

    # Result summary
    story.append(Paragraph("Analysis Summary", section_style))
    summary_data = [
        ["Skin Type", skin_type],
        ["Confidence", f"{entry['confidence'][skin_type]}%"],
        ["Date", entry["timestamp"]],
    ]
    for cn in CLASS_NAMES:
        summary_data.append([f"  {cn} Score", f"{entry['confidence'][cn]}%"])

    t = Table(summary_data, colWidths=[2.5 * inch, 4 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#fff0f3")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#ff4d6d")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ROWBACKGROUND", (0, 0), (-1, -1), [colors.white, colors.HexColor("#fff9fa")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#ffcad4")),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    # Description
    story.append(Paragraph("About Your Skin Type", section_style))
    story.append(Paragraph(tips["description"], body_style))

    # Morning/Night Routine
    story.append(Paragraph("Recommended Routine", section_style))
    routine_data = [["Morning Routine", "Night Routine"]]
    morning = tips["routine"]["morning"]
    night = tips["routine"]["night"]
    for i in range(max(len(morning), len(night))):
        routine_data.append([
            morning[i] if i < len(morning) else "",
            night[i] if i < len(night) else ""
        ])
    rt = Table(routine_data, colWidths=[3.2 * inch, 3.2 * inch])
    rt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ff4d6d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#ffcad4")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUND", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fff9fa")]),
    ]))
    story.append(rt)
    story.append(Spacer(1, 10))

    # Do's and Don'ts
    story.append(Paragraph("Do's and Don'ts", section_style))
    dos_donts_data = [["✓  Do's", "✗  Don'ts"]]
    dos = tips["dos"]
    donts = tips["donts"]
    for i in range(max(len(dos), len(donts))):
        dos_donts_data.append([
            dos[i] if i < len(dos) else "",
            donts[i] if i < len(donts) else ""
        ])
    ddt = Table(dos_donts_data, colWidths=[3.2 * inch, 3.2 * inch])
    ddt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#00aa66")),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#ff4d6d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#eeeeee")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUND", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fff9")]),
    ]))
    story.append(ddt)
    story.append(Spacer(1, 10))

    # Products
    story.append(Paragraph("Dermatologist-Recommended Products", section_style))
    for p in products:
        prod_data = [
            [Paragraph(f"<b>{p['name']}</b>", body_style), Paragraph(f"<i>{p['badge']}</i>", badge_style)],
            [Paragraph(f"Brand: {p['brand']} | Type: {p['type']}", body_style), ""],
            [Paragraph(p['why'], body_style), ""],
        ]
        pt = Table(prod_data, colWidths=[4.5 * inch, 2 * inch])
        pt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff9fa")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#ffcad4")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("SPAN", (0, 1), (1, 1)),
            ("SPAN", (0, 2), (1, 2)),
        ]))
        story.append(pt)
        story.append(Spacer(1, 6))

    # Footer
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#ffcad4")))
    footer_style = ParagraphStyle("footer", fontSize=8, textColor=colors.HexColor("#aaaaaa"),
                                   alignment=TA_CENTER, spaceBefore=8)
    story.append(Paragraph("Generated by SkinSense AI • For informational purposes only • Consult a dermatologist for medical advice", footer_style))

    doc.build(story)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True,
                     download_name=f"SkinSense_Report_{skin_type}_{entry_id[:8]}.pdf",
                     mimetype="application/pdf")

# ─────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
