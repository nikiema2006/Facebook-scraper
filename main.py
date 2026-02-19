"""
╔══════════════════════════════════════════════════════════════╗
║       FACEBOOK PROSPECTION SCRAPER - BURKINA FASO           ║
║       Collecte complète pour création de sites web          ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import json
import csv
import time
import logging
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict, field

# ─── CONFIGURATION ────────────────────────────────────────────
ACCESS_TOKEN   = os.getenv("FB_ACCESS_TOKEN", "EAAMpmgmpIJ4BQx3EZBW9HTKCzHrB76H8B4oE5pZAJx0FyaxESN4dCn3hRGagMSJZA0cpZCAdiFapbGKIEA63t6Enudf4dRMhgq6EhN2jeXT3K35KoK3EOUYBgt7FbTZBcZBF6tOV9V8PwWeWjtXKgVUD5HfIprl4WhdEBNRbmShGmBwI2GIjZANXkUfPX1KcgZBkagZDZD")
GRAPH_API_URL  = "https://graph.facebook.com/v19.0"
OUTPUT_DIR     = Path("output")
MAX_WORKERS    = 5
DELAY_BETWEEN  = 0.3
MAX_POSTS      = 20
MAX_PHOTOS     = 10

BUSINESS_CATEGORIES = [
    "Restaurant", "Hôtel", "Boutique", "Agence", "Pharmacie",
    "Clinique", "Banque", "Supermarché", "Garage", "École",
    "Cabinet", "Salon de coiffure", "Imprimerie", "Transport",
    "Téléphonie", "Immobilier", "BTP", "Informatique", "Mode",
    "Bijouterie", "Électronique", "Agriculture", "ONG"
]

LOCATIONS = [
    "Ouagadougou", "Bobo-Dioulasso", "Koudougou",
    "Banfora", "Ouahigouya", "Burkina Faso"
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("scraper.log"), logging.StreamHandler()]
)
log = logging.getLogger(__name__)


# ─── MODÈLES DE DONNÉES ───────────────────────────────────────
@dataclass
class PostAnalysis:
    post_id: str = ""
    message: str = ""
    created_time: str = ""
    likes: int = 0
    comments: int = 0
    shares: int = 0
    post_type: str = ""
    link: str = ""
    picture: str = ""
    engagement_score: float = 0.0

@dataclass
class BusinessProfile:
    # Identité
    page_id: str = ""
    name: str = ""
    category: str = ""
    category_list: list = field(default_factory=list)
    description: str = ""
    about: str = ""
    mission: str = ""
    # Contact
    phone: str = ""
    email: str = ""
    website: str = ""
    address: str = ""
    city: str = ""
    country: str = ""
    latitude: float = 0.0
    longitude: float = 0.0
    zip_code: str = ""
    # Réseaux
    facebook_url: str = ""
    instagram: str = ""
    whatsapp: str = ""
    followers: int = 0
    likes: int = 0
    checkins: int = 0
    rating: float = 0.0
    rating_count: int = 0
    # Horaires
    hours: dict = field(default_factory=dict)
    is_always_open: bool = False
    # Médias
    profile_picture: str = ""
    cover_picture: str = ""
    photos: list = field(default_factory=list)
    # Posts & Analyse
    posts: list = field(default_factory=list)
    avg_engagement: float = 0.0
    best_post: dict = field(default_factory=dict)
    posting_frequency: str = ""
    top_hashtags: list = field(default_factory=list)
    # Méta
    scraped_at: str = ""
    profile_complete: int = 0


# ─── CLIENT API FACEBOOK ──────────────────────────────────────
class FacebookAPIClient:
    def __init__(self, token: str):
        self.token = token
        self._last_request_time = 0

    def _rate_limit(self):
        elapsed = time.time() - self._last_request_time
        if elapsed < DELAY_BETWEEN:
            time.sleep(DELAY_BETWEEN - elapsed)
        self._last_request_time = time.time()

    def _get(self, endpoint: str, params: dict = {}) -> dict:
        """Requête GET avec retry automatique"""
        params = dict(params)
        params["access_token"] = self.token
        url = f"{GRAPH_API_URL}/{endpoint}"
        
        for attempt in range(3):
            self._rate_limit()
            try:
                r = requests.get(url, params=params, timeout=15)
                if r.status_code == 429:
                    wait = 2 ** attempt * 10
                    log.warning(f"Rate limit. Pause {wait}s...")
                    time.sleep(wait)
                    continue
                r.raise_for_status()
                return r.json()
            except Exception as e:
                if attempt == 2:
                    log.error(f"Échec {endpoint}: {e}")
                    return {}
                time.sleep(2 ** attempt)
        return {}

    def search_pages(self, query: str, limit: int = 25) -> list:
        """Recherche des pages Facebook par mots-clés"""
        pages = []
        params = {
            "q": query, "type": "page", "limit": min(limit, 25),
            "fields": "id,name,category,location,fan_count"
        }
        data = self._get("search", params)
        while data:
            pages.extend(data.get("data", []))
            if len(pages) >= limit:
                break
            after = data.get("paging", {}).get("cursors", {}).get("after")
            if after and len(pages) < limit:
                params["after"] = after
                data = self._get("search", params)
            else:
                break
        log.info(f"  [SEARCH] '{query}' → {len(pages)} résultats")
        return pages[:limit]

    def get_page_details(self, page_id: str) -> dict:
        """Tous les détails d'une page (infos, contact, médias)"""
        fields = ",".join([
            "id", "name", "category", "category_list",
            "description", "about", "mission",
            "phone", "emails", "website",
            "location", "single_line_address",
            "latitude", "longitude",
            "fan_count", "followers_count",
            "checkins", "overall_star_rating", "rating_count",
            "hours", "is_always_open",
            "picture.type(large)", "cover", "link",
            "instagram_business_account", "whatsapp_number"
        ])
        return self._get(page_id, {"fields": fields})

    def get_page_photos(self, page_id: str, limit: int = 10) -> list:
        """Photos d'une page"""
        data = self._get(
            f"{page_id}/photos",
            {"fields": "picture,images,name,created_time", "limit": limit}
        )
        return data.get("data", [])

    def get_page_posts(self, page_id: str, limit: int = 20) -> list:
        """Posts récents (90 derniers jours)"""
        since = int((datetime.now() - timedelta(days=90)).timestamp())
        data = self._get(
            f"{page_id}/posts",
            {
                "fields": "id,message,created_time,type,picture,link,"
                          "likes.limit(0).summary(true),"
                          "comments.limit(0).summary(true),shares",
                "limit": limit, "since": since
            }
        )
        return data.get("data", [])


# ─── ANALYSEUR ────────────────────────────────────────────────
class BusinessAnalyzer:

    @staticmethod
    def analyze_posts(raw_posts: list):
        if not raw_posts:
            return [], {}, "Inactif", []
        
        analyzed = []
        hashtags = {}
        
        for p in raw_posts:
            likes    = p.get("likes", {}).get("summary", {}).get("total_count", 0)
            comments = p.get("comments", {}).get("summary", {}).get("total_count", 0)
            shares   = (p.get("shares") or {}).get("count", 0)
            score    = likes + (comments * 2) + (shares * 3)
            
            post = PostAnalysis(
                post_id=p.get("id", ""),
                message=p.get("message", "")[:500],
                created_time=p.get("created_time", ""),
                likes=likes, comments=comments, shares=shares,
                post_type=p.get("type", "status"),
                link=p.get("link", ""),
                picture=p.get("picture", ""),
                engagement_score=score
            )
            analyzed.append(post)
            
            # Extraction hashtags
            for word in p.get("message", "").split():
                if word.startswith("#"):
                    tag = word.lower().strip("#.,!?")
                    hashtags[tag] = hashtags.get(tag, 0) + 1
        
        analyzed.sort(key=lambda x: x.engagement_score, reverse=True)
        best = asdict(analyzed[0]) if analyzed else {}
        
        n = len(raw_posts)
        if n >= 15:    freq = "Très actif (15+ posts/90j)"
        elif n >= 6:   freq = "Actif (6-14 posts/90j)"
        elif n >= 2:   freq = "Peu actif (2-5 posts/90j)"
        else:          freq = "Inactif (0-1 post/90j)"
        
        top_tags = sorted(hashtags.items(), key=lambda x: x[1], reverse=True)[:10]
        return [asdict(p) for p in analyzed], best, freq, [t[0] for t in top_tags]

    @staticmethod
    def calculate_completeness(p: BusinessProfile) -> int:
        score = 0
        checks = {
            "name": 5, "description": 10, "about": 5,
            "phone": 15, "email": 10, "website": 10,
            "address": 10, "profile_picture": 5, "cover_picture": 5,
            "photos": 5, "posts": 10, "hours": 5,
            "followers": 5, "rating": 5, "instagram": 5, "whatsapp": 5
        }
        for f, pts in checks.items():
            v = getattr(p, f, None)
            if v and v != 0 and v != [] and v != {}:
                score += pts
        return min(score, 100)


# ─── SCRAPER PRINCIPAL ────────────────────────────────────────
class BurkinaBusinessScraper:
    def __init__(self, token: str):
        self.api      = FacebookAPIClient(token)
        self.analyzer = BusinessAnalyzer()
        self.profiles: list[BusinessProfile] = []
        self.seen_ids = set()
        OUTPUT_DIR.mkdir(exist_ok=True)

    def build_profile(self, page_id: str) -> Optional[BusinessProfile]:
        """Construit un profil complet pour une page"""
        try:
            raw = self.api.get_page_details(page_id)
            if not raw or "id" not in raw:
                return None
            
            p = BusinessProfile()
            p.scraped_at = datetime.now().isoformat()
            p.page_id    = raw.get("id", "")
            p.name       = raw.get("name", "")
            p.category   = raw.get("category", "")
            p.category_list = [c.get("name","") for c in raw.get("category_list", [])]
            p.description = raw.get("description", "")
            p.about       = raw.get("about", "")
            p.mission     = raw.get("mission", "")
            p.phone       = raw.get("phone", "") or raw.get("whatsapp_number", "")
            p.website     = raw.get("website", "")
            emails        = raw.get("emails", [])
            p.email       = emails[0] if emails else ""
            p.whatsapp    = raw.get("whatsapp_number", "")
            
            loc = raw.get("location", {})
            p.address   = raw.get("single_line_address", "") or loc.get("street", "")
            p.city      = loc.get("city", "")
            p.country   = loc.get("country", "Burkina Faso")
            p.zip_code  = loc.get("zip", "")
            p.latitude  = loc.get("latitude", 0.0)
            p.longitude = loc.get("longitude", 0.0)
            
            p.followers    = raw.get("followers_count", 0) or raw.get("fan_count", 0)
            p.likes        = raw.get("fan_count", 0)
            p.checkins     = raw.get("checkins", 0)
            p.rating       = raw.get("overall_star_rating", 0.0)
            p.rating_count = raw.get("rating_count", 0)
            p.facebook_url = raw.get("link", f"https://facebook.com/{page_id}")
            p.instagram    = (raw.get("instagram_business_account") or {}).get("id", "")
            p.hours        = raw.get("hours", {})
            p.is_always_open = raw.get("is_always_open", False)
            
            pic = raw.get("picture", {})
            p.profile_picture = (pic.get("data") or {}).get("url", "") if isinstance(pic, dict) else ""
            cover = raw.get("cover", {})
            p.cover_picture = cover.get("source", "") if isinstance(cover, dict) else ""
            
            photos_raw = self.api.get_page_photos(page_id, MAX_PHOTOS)
            p.photos = [
                (ph.get("images") or [{}])[0].get("source", ph.get("picture", ""))
                for ph in photos_raw
            ]
            
            raw_posts = self.api.get_page_posts(page_id, MAX_POSTS)
            p.posts, p.best_post, p.posting_frequency, p.top_hashtags = \
                self.analyzer.analyze_posts(raw_posts)
            
            if p.posts:
                p.avg_engagement = round(
                    sum(post.get("engagement_score", 0) for post in p.posts) / len(p.posts), 2
                )
            
            p.profile_complete = self.analyzer.calculate_completeness(p)
            log.info(f"    ✓ [{p.profile_complete:3d}%] {p.name:<40} | {p.followers:>6} abonnés | {p.city}")
            return p
            
        except Exception as e:
            log.error(f"Erreur profil {page_id}: {e}")
            return None

    def scrape_query(self, query: str, limit: int = 10):
        pages = self.api.search_pages(query, limit)
        new_pages = [p for p in pages if p["id"] not in self.seen_ids]
        
        for p in new_pages:
            self.seen_ids.add(p["id"])
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(
                lambda p: self.build_profile(p["id"]), new_pages
            ))
        
        for r in results:
            if r:
                self.profiles.append(r)

    def run_full_scan(self, limit_per_query: int = 10):
        log.info("=" * 65)
        log.info("  DÉMARRAGE DU SCAN - ENTREPRISES BURKINA FASO")
        log.info("=" * 65)
        
        queries = [f"{cat} {loc}" for cat in BUSINESS_CATEGORIES for loc in LOCATIONS[:3]]
        queries += [
            "entreprise Ouagadougou", "agence Burkina Faso",
            "PME Ouagadougou", "startup Burkina", "commerce Bobo-Dioulasso"
        ]
        
        for i, q in enumerate(queries, 1):
            log.info(f"[{i}/{len(queries)}] → {q}")
            self.scrape_query(q, limit_per_query)
            time.sleep(1)
        
        log.info(f"\n{'='*65}")
        log.info(f"  SCAN TERMINÉ : {len(self.profiles)} profils collectés")
        log.info(f"{'='*65}\n")

    def export_all(self):
        if not self.profiles:
            log.warning("Aucun profil à exporter.")
            return
        
        self.profiles.sort(key=lambda x: x.profile_complete, reverse=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON
        json_path = OUTPUT_DIR / f"burkina_{ts}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump([asdict(p) for p in self.profiles], f, ensure_ascii=False, indent=2)
        
        # CSV
        csv_path = OUTPUT_DIR / f"burkina_{ts}.csv"
        fields = [
            "page_id","name","category","city","phone","email","website",
            "followers","rating","profile_complete","posting_frequency",
            "avg_engagement","facebook_url","profile_picture","address","whatsapp"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows([asdict(p) for p in self.profiles])
        
        # HTML
        html_path = OUTPUT_DIR / f"rapport_{ts}.html"
        from report_generator import generate_html_report
        generate_html_report(self.profiles, html_path)
        
        log.info(f"✓ JSON  : {json_path}")
        log.info(f"✓ CSV   : {csv_path}")
        log.info(f"✓ HTML  : {html_path}")
        return json_path, csv_path, html_path


if __name__ == "__main__":
    print("\n🇧🇫 Facebook Prospection Scraper - Burkina Faso\n")
    token = os.getenv("FB_ACCESS_TOKEN") or input("Entrez votre Facebook Access Token: ").strip()
    
    scraper = BurkinaBusinessScraper(token)
    scraper.run_full_scan(limit_per_query=10)
    scraper.export_all()
    print("\n✅ Terminé ! Consultez le dossier output/")
