"""In-memory data store with mock data. Used for development and demos only."""

from __future__ import annotations

import hashlib
import secrets
import threading
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

from app.mock_data import build_mock_data, build_mock_product_summary
from app.schemas import (
    Marketplace,
    OwnProductSummary,
    Product,
    ProductAnalytics,
    ProductDynamicsPoint,
    Review,
    ReviewAnalysis,
    Role,
    Sentiment,
    SentimentShare,
    ThemeStat,
    User,
)

TOKEN_TTL_SECONDS = 8 * 3600
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 10


class AuthError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ConflictError(Exception):
    pass


class NotFoundError(Exception):
    pass


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    _, salt, digest = stored.split("$", 2)
    candidate = hash_password(password, salt).split("$", 2)[2]
    return secrets.compare_digest(candidate, digest)


@dataclass
class UserRecord:
    user: User
    password_hash: str


@dataclass
class _LoginAttempts:
    count: int = 0
    locked_until: datetime | None = None


@dataclass
class Store:
    users: dict[int, UserRecord] = field(default_factory=dict)
    tokens: dict[str, tuple[int, datetime]] = field(default_factory=dict)
    attempts: dict[str, _LoginAttempts] = field(default_factory=dict)
    marketplaces: list[Marketplace] = field(default_factory=list)
    products: list[Product] = field(default_factory=list)
    reviews: list[Review] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def __post_init__(self) -> None:
        self._next_user_id = max(self.users, default=0) + 1

    # --- Auth (UC-1) ---
    def login(self, login: str, password: str) -> tuple[str, int]:
        login = login.strip().lower()
        now = datetime.now(timezone.utc)
        with self.lock:
            state = self.attempts.setdefault(login, _LoginAttempts())
            if state.locked_until and state.locked_until > now:
                minutes = max(1, int((state.locked_until - now).total_seconds() // 60) + 1)
                raise AuthError(429, f"Слишком много неудачных попыток. Повторите через {minutes} мин.")

            record = next((r for r in self.users.values() if r.user.login == login), None)
            if record is None or not verify_password(password, record.password_hash):
                state.count += 1
                if state.count >= MAX_FAILED_ATTEMPTS:
                    state.count = 0
                    state.locked_until = now + timedelta(minutes=LOCKOUT_MINUTES)
                    raise AuthError(429, "Слишком много неудачных попыток. Вход временно заблокирован.")
                raise AuthError(401, "Неверный логин или пароль.")

            if not record.user.active:
                raise AuthError(403, "Учётная запись заблокирована.")

            state.count = 0
            state.locked_until = None
            token = secrets.token_urlsafe(32)
            self.tokens[token] = (record.user.id, now + timedelta(seconds=TOKEN_TTL_SECONDS))
            return token, TOKEN_TTL_SECONDS

    def user_by_token(self, token: str) -> User | None:
        with self.lock:
            entry = self.tokens.get(token)
            if entry is None:
                return None
            user_id, expires_at = entry
            if expires_at <= datetime.now(timezone.utc):
                self.tokens.pop(token, None)
                return None
            record = self.users.get(user_id)
            return record.user if record else None

    def logout(self, token: str) -> None:
        with self.lock:
            self.tokens.pop(token, None)

    # --- Users (UC-7) ---
    def list_users(self) -> list[User]:
        with self.lock:
            return [r.user for r in sorted(self.users.values(), key=lambda r: r.user.id)]

    def create_user(self, login: str, password: str, role: Role) -> User:
        login = login.strip().lower()
        with self.lock:
            if any(r.user.login == login for r in self.users.values()):
                raise ConflictError("Пользователь с таким логином уже существует.")
            user = User(
                id=self._next_user_id,
                login=login,
                role=role,
                active=True,
                created_at=datetime.now(timezone.utc),
            )
            self._next_user_id += 1
            self.users[user.id] = UserRecord(user=user, password_hash=hash_password(password))
            return user

    def update_user(
        self,
        user_id: int,
        *,
        role: Role | None = None,
        active: bool | None = None,
        password: str | None = None,
    ) -> User:
        with self.lock:
            record = self.users.get(user_id)
            if record is None:
                raise NotFoundError("Пользователь не найден.")
            changes: dict[str, object] = {}
            if role is not None:
                changes["role"] = role
            if active is not None:
                changes["active"] = active
            record.user = record.user.model_copy(update=changes)
            if password is not None:
                record.password_hash = hash_password(password)
            if record.user.active is False:
                self._drop_user_tokens(user_id)
            return record.user

    def delete_user(self, user_id: int) -> None:
        with self.lock:
            if user_id not in self.users:
                raise NotFoundError("Пользователь не найден.")
            del self.users[user_id]
            self._drop_user_tokens(user_id)

    def _drop_user_tokens(self, user_id: int) -> None:
        for token in [t for t, (uid, _) in self.tokens.items() if uid == user_id]:
            self.tokens.pop(token, None)

    # --- Products (UC-13, UC-14) ---
    def product_by_id(self, product_id: int) -> Product | None:
        return next((p for p in self.products if p.id == product_id), None)

    def own_products(self) -> list[Product]:
        return sorted((p for p in self.products if p.own), key=lambda p: p.id)

    def product_summary(self, product: Product) -> OwnProductSummary:
        marketplace = next((m.name for m in self.marketplaces if m.id == product.marketplace_id), "")
        last_review_at = max(
            (r.published_at for r in self.reviews if r.product_id == product.id and r.kind == "review"),
            default=None,
        )
        return build_mock_product_summary(product, marketplace, last_review_at)

    def product_analytics(
        self,
        product: Product,
        date_from: datetime,
        date_to: datetime,
        review_date_from: datetime | None = None,
        review_date_to: datetime | None = None,
    ) -> ProductAnalytics:
        # Aggregate only the mock reviews in the filter: all or by date.
        items = sorted(
            (
                r
                for r in self.reviews
                if r.product_id == product.id
                and r.kind == "review"
                and (review_date_from is None or r.published_at >= review_date_from)
                and (review_date_to is None or r.published_at <= review_date_to)
            ),
            key=lambda r: r.published_at,
            reverse=True,
        )
        total = len(items)
        ratings = [r.rating for r in items if r.rating is not None]

        sentiment_order = (Sentiment.POSITIVE, Sentiment.NEUTRAL, Sentiment.NEGATIVE)
        sentiment_counts = {s: 0 for s in sentiment_order}
        for r in items:
            sentiment_counts[r.sentiment or Sentiment.NEUTRAL] += 1
        sentiments = [
            SentimentShare(
                sentiment=s,
                count=sentiment_counts[s],
                share=round(sentiment_counts[s] / total, 4) if total else 0.0,
            )
            for s in sentiment_order
        ]

        theme_totals: dict[str, int] = {}
        theme_negatives: dict[str, int] = {}
        for r in items:
            for theme in r.themes:
                if theme in {"спам", "вопрос"}:
                    continue
                theme_totals[theme] = theme_totals.get(theme, 0) + 1
                if r.sentiment == Sentiment.NEGATIVE:
                    theme_negatives[theme] = theme_negatives.get(theme, 0) + 1
        ordered_themes = sorted(theme_totals, key=lambda t: (-theme_totals[t], t))
        themes = [
            ThemeStat(
                theme=theme,
                count=theme_totals[theme],
                share=round(theme_totals[theme] / total, 4) if total else 0.0,
                negative_share=round(theme_negatives.get(theme, 0) / theme_totals[theme], 4),
            )
            for theme in ordered_themes
        ]

        buckets: dict[date, list[Review]] = {}
        for r in items:
            day = r.published_at.astimezone(timezone.utc).date()
            week_start = day - timedelta(days=day.weekday())
            buckets.setdefault(week_start, []).append(r)
        dynamics = []
        for week_start in sorted(buckets):
            bucket = buckets[week_start]
            bucket_ratings = [r.rating for r in bucket if r.rating is not None]
            dynamics.append(
                ProductDynamicsPoint(
                    period_start=week_start,
                    reviews_count=len(bucket),
                    average_rating=round(sum(bucket_ratings) / len(bucket_ratings), 2) if bucket_ratings else None,
                )
            )

        summary = self.product_summary(product)
        if review_date_from is None and review_date_to is None:
            # No date filter: the period cards show the all-time values.
            total_reviews = summary.reviews_count
            average_rating = summary.rating
        else:
            total_reviews = total
            average_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

        return ProductAnalytics(
            product=summary,
            date_from=date_from,
            date_to=date_to,
            total_reviews=total_reviews,
            average_rating=average_rating,
            sentiments=sentiments,
            themes=themes,
            dynamics=dynamics,
            reviews=items,
        )

    # --- Reviews (UC-2, UC-3) ---
    def review_by_id(self, review_id: int) -> Review | None:
        return next((r for r in self.reviews if r.id == review_id), None)

    def review_analysis(self, review: Review) -> ReviewAnalysis:
        confidence = 0.95 if review.sentiment.value != "neutral" else 0.8
        return ReviewAnalysis(
            review_id=review.id,
            sentiment=review.sentiment,
            confidence=confidence,
            themes=review.themes,
            suspicious=review.suspicious,
            analyzed_at=review.published_at,
        )


def _seed_users() -> dict[int, UserRecord]:
    now = datetime.now(timezone.utc)
    seed = [
        (1, "admin", "admin12345", Role.ADMIN, now - timedelta(days=30)),
        (2, "manager", "manager12345", Role.USER, now - timedelta(days=21)),
        (3, "analyst", "analyst12345", Role.USER, now - timedelta(days=10)),
    ]
    return {
        uid: UserRecord(
            user=User(id=uid, login=login, role=role, active=True, created_at=created),
            password_hash=hash_password(password),
        )
        for uid, login, password, role, created in seed
    }


def create_store() -> Store:
    marketplaces, products, reviews = build_mock_data()
    return Store(
        users=_seed_users(),
        marketplaces=marketplaces,
        products=products,
        reviews=reviews,
    )


store = create_store()
