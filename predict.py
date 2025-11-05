import sys
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0' 
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import load_img, img_to_array

model = load_model("swine_skin_disease_models.keras")

class_names = ['Erysipelas', 'Healthy', 'Sunburn', 'Swinepox', 'Unknown']

# Disease information database
disease_info = {
    'Erysipelas': {
        'symptoms': [
            'Red diamond-shaped skin lesions',
            'Fever and lethargy',
            'Loss of appetite',
            'Lameness in affected areas',
            'Swollen joints',
            'Difficulty breathing in severe cases'
        ],
        'recommended_actions': [
            'Isolate affected animals immediately',
            'Contact veterinarian for antibiotic treatment',
            'Administer penicillin as prescribed by vet',
            'Improve sanitation and hygiene',
            'Vaccinate healthy pigs to prevent spread',
            'Monitor temperature and appetite daily'
        ]
    },
    'Healthy': {
        'symptoms': [
            'Normal pink skin coloration',
            'Active and alert behavior',
            'Good appetite',
            'Normal body temperature',
            'Clear eyes and nose'
        ],
        'recommended_actions': [
            'Continue regular feeding schedule',
            'Maintain proper housing conditions',
            'Regular health monitoring',
            'Keep vaccination schedule up to date',
            'Ensure clean water supply',
            'Monitor for any changes in behavior'
        ]
    },
    'Sunburn': {
        'symptoms': [
            'Red, inflamed skin',
            'Blistering on exposed areas',
            'Pain and discomfort',
            'Peeling skin',
            'Avoiding sunlight',
            'Restlessness due to discomfort'
        ],
        'recommended_actions': [
            'Provide adequate shade immediately',
            'Apply cooling treatments to affected areas',
            'Use zinc oxide or protective creams',
            'Ensure access to cool, clean water',
            'Move animals to shaded areas during peak sun hours',
            'Consider installing shade structures'
        ]
    },
    'Swinepox': {
        'symptoms': [
            'Small red spots on skin',
            'Pustules that develop into scabs',
            'Lesions on belly, inner thighs, and ears',
            'Mild fever',
            'Reduced appetite',
            'Scratching affected areas'
        ],
        'recommended_actions': [
            'Isolate affected animals',
            'Keep affected areas clean and dry',
            'Apply antiseptic to prevent secondary infections',
            'Provide supportive care with good nutrition',
            'Monitor for secondary bacterial infections',
            'Consult veterinarian for severe cases'
        ]
    },
    'Unknown': {
        'symptoms': [
            'Unknown'
        ],
        'recommended_actions': [
            'Unknown'
        ]
    }
}

target_size = (224, 224)

def preprocess_image(image_path):
    """Load and preprocess the image for prediction."""
    img = load_img(image_path, target_size=target_size)
    img_array = img_to_array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def main():
    if len(sys.argv) != 2:
        print("Usage: python predict.py <image_path>")
        sys.exit(1)

    image_path = sys.argv[1]

    if not os.path.exists(image_path):
        print(f"Error: File '{image_path}' not found.")
        sys.exit(1)

    try:
        image = preprocess_image(image_path)
        prediction = model.predict(image, verbose=0) 
        predicted_class = class_names[np.argmax(prediction)]
        confidence = float(np.max(prediction) * 100)  

        print(f"\nImage: {image_path}")
        print(f"Predicted Disease: {predicted_class}")
        print(f"Confidence: {confidence:.2f}%\n")

        import json
        
        # Get disease information
        disease_data = disease_info.get(predicted_class, disease_info['Unknown'])
        
        result = {
            "prediction": predicted_class,
            "confidence": round(confidence, 2),
            "symptoms": disease_data['symptoms'],
            "recommended_actions": disease_data['recommended_actions']
        }
        print(json.dumps(result))
        
    except Exception as e:
        print(f"Error during prediction: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()