import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel


SCENES = [
    "une plage", "une montagne enneigee", "une foret", "un desert",
    "une ville avec des gratte-ciels", "une campagne agricole",
    "une interieur de maison", "une rue commerciale",
    "un monument historique", "une autoroute",
    "un lac", "une zone industrielle",
]

SEASONS = ["ete", "hiver", "printemps", "automne"]
DAYTIME = ["le matin", "midi", "l'apres-midi", "le soir au coucher du soleil", "la nuit"]


class ContentAnalyzer:
    def __init__(self, model_name="openai/clip-vit-base-patch32"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = CLIPModel.from_pretrained(model_name).to(self.device)
        self.processor = CLIPProcessor.from_pretrained(model_name)

    def _score(self, image, labels):
        inputs = self.processor(text=labels, images=image, return_tensors="pt", padding=True)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = self.model(**inputs)
        probs = outputs.logits_per_image.softmax(dim=1)[0]
        ranked = sorted(zip(labels, probs.tolist()), key=lambda x: -x[1])
        return ranked

    def analyze(self, image_path):
        image = Image.open(image_path).convert("RGB")
        return {
            "scene": self._score(image, SCENES)[:3],
            "saison": self._score(image, SEASONS)[0],
            "moment_journee": self._score(image, DAYTIME)[0],
        }
