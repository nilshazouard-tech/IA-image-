import itertools
import math


def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def photo_credibility(exif, predictions=None, content=None):
    score = 20.0

    if exif:
        if exif.get("date"):
            score += 20
        if exif.get("camera"):
            score += 5
        if exif.get("gps"):
            return 98.0

    if predictions:
        best = predictions[0]
        total_top5 = sum(p["confidence"] for p in predictions) or 1.0
        relative = best["confidence"] / total_top5
        score += min(35.0, relative * 100)

    if content:
        season_score = content["saison"][1]
        moment_score = content["moment_journee"][1]
        score += (season_score + moment_score) * 10

    return round(min(score, 95.0), 1)


def aggregate_credibility(scores, positions=None, agreement_km=100):
    if not scores:
        return 0.0, "🔴 aucune"

    credibility = sum(scores) / len(scores)

    agreement_note = ""
    if positions and len(positions) >= 2:
        max_dist = max(
            haversine(a[0], a[1], b[0], b[1])
            for a, b in itertools.combinations(positions, 2)
        )
        if max_dist <= agreement_km:
            bonus = min(20.0, (len(scores) - 1) * 5)
            credibility = min(98.0, credibility + bonus)
            agreement_note = f" · {len(scores)} photos concordantes (±{max_dist:.0f} km)"
        else:
            agreement_note = f" · ⚠️ photos dispersées (jusqu'à {max_dist:.0f} km entre elles)"

    credibility = round(credibility, 1)
    if credibility >= 75:
        label = "🟢 élevée"
    elif credibility >= 50:
        label = "🟡 moyenne"
    elif credibility >= 30:
        label = "🟠 faible"
    else:
        label = "🔴 très faible"

    return credibility, label + agreement_note
