import torch
import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1

device = "cpu"

mtcnn = MTCNN(
    image_size=160,
    margin=20,
    device=device
)

model = InceptionResnetV1(
    pretrained="vggface2"
).eval().to(device)

target_embedding = None

# Improved threshold for better matching
# Lower distance = better match
# Typical range: 0.6 - 1.2
MATCH_THRESHOLD = 1.0


def get_embedding_from_path(path):
    try:
        img = Image.open(path).convert("RGB")

        face = mtcnn(img)

        if face is None:
            return None

        face = face.unsqueeze(0).to(device)

        with torch.no_grad():
            emb = model(face)

        return emb[0].cpu().numpy()

    except Exception as e:
        print("Face Load Error:", e)
        return None


def set_target_face(path):
    global target_embedding

    target_embedding = get_embedding_from_path(path)

    if target_embedding is not None:
        print(f"✅ Target face loaded successfully")
    else:
        print(f"❌ Failed to load target face")

    return target_embedding is not None


def compare_faces(frame):
    global target_embedding

    if target_embedding is None:
        return False

    try:
        # BGR to RGB
        img = Image.fromarray(frame[:, :, ::-1])

        face = mtcnn(img)

        if face is None:
            return False

        face = face.unsqueeze(0).to(device)

        with torch.no_grad():
            emb = model(face)

        emb = emb[0].cpu().numpy()

        distance = np.linalg.norm(target_embedding - emb)
        
        # Debug logging (commented out for production)
        # if distance < 1.5:  # Only log potential matches
        #     print(f"Face distance: {distance:.3f} - Match: {distance < MATCH_THRESHOLD}")

        return distance < MATCH_THRESHOLD

    except Exception as e:
        # Uncomment for debugging
        # print("Face Compare Error:", e)
        return False
