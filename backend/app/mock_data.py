"""Deterministic mock data for marketplaces, products and reviews. No network access."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from app.schemas import (
    Marketplace,
    OwnProductSummary,
    Product,
    ProductAnalytics,
    ProductDynamicsPoint,
    Review,
    Sentiment,
    SentimentShare,
    ThemeStat,
)

Theme = str

# Precomputed mock cards for own products (UC-13). Values are hardcoded, not calculated.
_MOCK_PRODUCT_STATS: dict[int, tuple[float, int, int]] = {
    1: (4.7, 128, 14),
    2: (4.2, 96, 9),
    3: (4.5, 74, 11),
}

# Precomputed mock analytics per own product (UC-14).
# (theme, count, share, negative_share)
_MOCK_ANALYTICS: dict[int, dict[str, object]] = {
    1: {
        "total_reviews": 128,
        "average_rating": 4.7,
        "sentiments": [(Sentiment.POSITIVE, 96, 0.75), (Sentiment.NEUTRAL, 22, 0.17), (Sentiment.NEGATIVE, 10, 0.08)],
        "themes": [
            ("качество", 64, 0.5, 0.09),
            ("доставка", 38, 0.3, 0.16),
            ("цена", 27, 0.21, 0.22),
            ("размер", 19, 0.15, 0.26),
            ("упаковка", 14, 0.11, 0.14),
        ],
    },
    2: {
        "total_reviews": 96,
        "average_rating": 4.2,
        "sentiments": [(Sentiment.POSITIVE, 64, 0.67), (Sentiment.NEUTRAL, 21, 0.22), (Sentiment.NEGATIVE, 11, 0.11)],
        "themes": [
            ("качество", 48, 0.5, 0.15),
            ("цена", 29, 0.3, 0.24),
            ("доставка", 22, 0.23, 0.18),
            ("комфорт", 17, 0.18, 0.12),
            ("упаковка", 11, 0.11, 0.09),
        ],
    },
    3: {
        "total_reviews": 74,
        "average_rating": 4.5,
        "sentiments": [(Sentiment.POSITIVE, 55, 0.74), (Sentiment.NEUTRAL, 12, 0.16), (Sentiment.NEGATIVE, 7, 0.1)],
        "themes": [
            ("качество", 41, 0.55, 0.1),
            ("доставка", 19, 0.26, 0.16),
            ("упаковка", 13, 0.18, 0.08),
            ("цена", 12, 0.16, 0.25),
            ("брак", 6, 0.08, 0.83),
        ],
    },
}


def build_mock_product_summary(
    product: Product,
    marketplace: str,
    last_review_at: datetime | None,
) -> OwnProductSummary:
    """Return a hardcoded mock card for an own product (UC-13)."""
    rating, reviews_count, questions_count = _MOCK_PRODUCT_STATS.get(product.id, (4.0, 0, 0))
    return OwnProductSummary(
        id=product.id,
        name=product.name,
        marketplace=marketplace,
        url=product.url,
        rating=rating,
        reviews_count=reviews_count,
        questions_count=questions_count,
        last_review_at=last_review_at,
    )


def mock_analytics_themes(product_id: int) -> list[str]:
    """Return mock theme names for the top themes of an own product."""
    stats = _MOCK_ANALYTICS.get(product_id)
    if stats is None:
        return []
    return [theme for theme, *_ in stats["themes"]]


def build_mock_product_analytics(
    product: Product,
    summary: OwnProductSummary,
    date_from: datetime,
    date_to: datetime,
    reviews: list[Review],
) -> ProductAnalytics:
    """Return hardcoded mock analytics for an own product (UC-14). No real calculations."""
    stats = _MOCK_ANALYTICS.get(product.id)
    if stats is None:
        stats = {"total_reviews": 0, "average_rating": None, "sentiments": [], "themes": []}

    sentiments = [
        SentimentShare(sentiment=sentiment, count=count, share=share)
        for sentiment, count, share in stats["sentiments"]
    ]
    themes = [
        ThemeStat(theme=theme, count=count, share=share, negative_share=negative_share)
        for theme, count, share, negative_share in stats["themes"]
    ]

    # Mock cards for the period: fixed values for 90 days and longer,
    # deterministic mock values for shorter custom periods.
    base_total = stats["total_reviews"]
    base_rating = stats["average_rating"]
    days = max(1, (date_to - date_from).days + 1)
    if days >= 90 or base_total == 0:
        total_reviews = base_total
        average_rating = base_rating
    else:
        period_rng = random.Random(f"{product.id}:{date_from.date()}:{date_to.date()}")
        total_reviews = max(1, min(base_total, round(base_total * days / 90 * period_rng.uniform(0.8, 1.2))))
        average_rating = (
            round(max(1.0, min(5.0, base_rating + period_rng.uniform(-0.4, 0.4))), 2)
            if base_rating is not None
            else None
        )

    # Mock weekly dynamics: deterministic values for the requested period.
    rng = random.Random(1000 + product.id)
    first_day = date_from.astimezone(timezone.utc).date()
    week_start = first_day - timedelta(days=first_day.weekday())
    weeks = min(13, max(1, (date_to - date_from).days // 7 + 1))
    dynamics = [
        ProductDynamicsPoint(
            period_start=week_start + timedelta(weeks=index),
            reviews_count=rng.randint(4, 18),
            average_rating=round(rng.uniform(3.8, 4.9), 2),
        )
        for index in range(weeks)
    ]

    return ProductAnalytics(
        product=summary,
        date_from=date_from,
        date_to=date_to,
        total_reviews=total_reviews,
        average_rating=average_rating,
        sentiments=sentiments,
        themes=themes,
        dynamics=dynamics,
        reviews=reviews,
    )

# (text, sentiment, themes, rating)
_REVIEW_TEMPLATES: list[tuple[str, Sentiment, list[Theme], int]] = [
    ("Отличная куртка, тепло даже в сильный мороз. Швы ровные, материал плотный.", Sentiment.POSITIVE, ["качество"], 5),
    ("Товар пришёл быстро, упаковка целая. Качество на высоте, рекомендую.", Sentiment.POSITIVE, ["доставка", "упаковка", "качество"], 5),
    ("Хороший рюкзак за свои деньги. Вмещает ноутбук и всё нужное на день.", Sentiment.POSITIVE, ["цена", "качество"], 5),
    ("Термос держит тепло весь день, кофе утром ещё горячий вечером.", Sentiment.POSITIVE, ["качество"], 5),
    ("Цена приятная, но цвет немного отличается от фото на сайте.", Sentiment.NEUTRAL, ["цена", "внешний вид"], 4),
    ("Размер соответствует таблице, село хорошо. Доставка в срок.", Sentiment.POSITIVE, ["размер", "доставка"], 5),
    ("Товар нормальный, но упаковка была помята, коробка пришла надорванной.", Sentiment.NEUTRAL, ["упаковка"], 3),
    ("Ожидал большего. Материал тонкий, швы расходятся после недели носки.", Sentiment.NEGATIVE, ["качество"], 2),
    ("Доставка задержалась на пять дней, курьер не предупредил. Сам товар неплохой.", Sentiment.NEGATIVE, ["доставка"], 2),
    ("Пришёл брак: сломанная застёжка. За возврат деньги вернули, но осадок остался.", Sentiment.NEGATIVE, ["качество", "брак"], 1),
    ("Размер маломерит на два пункта, пришлось заказывать заново.", Sentiment.NEGATIVE, ["размер"], 2),
    ("Цена выросла почти на треть за месяц, теперь покупать невыгодно.", Sentiment.NEGATIVE, ["цена"], 1),
    ("Упаковано отлично, в пузырчатой плёнке, ничего не поцарапалось.", Sentiment.POSITIVE, ["упаковка"], 5),
    ("Нормальный товар по среднему качеству, ничего особенного за эту цену.", Sentiment.NEUTRAL, ["цена", "качество"], 3),
    ("Застёжка крепкая, швы аккуратные, комфортно в мороз.", Sentiment.POSITIVE, ["качество", "комфорт"], 5),
    ("Запах химии от материала не выветривается уже вторую неделю.", Sentiment.NEGATIVE, ["качество"], 2),
    ("Цвет яркий, как на фото. Доволен покупкой.", Sentiment.POSITIVE, ["внешний вид"], 5),
    ("Небольшой вес, удобно носить весь день.", Sentiment.POSITIVE, ["комфорт"], 5),
    ("Доставка быстрая, курьер позвонил заранее.", Sentiment.POSITIVE, ["доставка"], 5),
    ("В целом неплохо, но молния заедает.", Sentiment.NEUTRAL, ["качество"], 3),
    ("Повторно заказал этот же товар для подарка, качество стабильное.", Sentiment.POSITIVE, ["качество"], 5),
    ("Дорого для такого качества, ожидал большего.", Sentiment.NEGATIVE, ["цена", "качество"], 2),
    ("Ужасно: товар пришёл грязным и с царапинами.", Sentiment.NEGATIVE, ["качество", "упаковка"], 1),
    ("Хорошая покупка, буду заказывать ещё.", Sentiment.POSITIVE, ["качество"], 5),
]

_QUESTIONS: list[str] = [
    "Подскажите, есть ли гарантия на этот товар?",
    "Какая максимальная температура воды для термоса?",
    "Можно ли стирать в машинке?",
    "Влезет ли ноутбук 15 дюймов?",
    "Подскажите замеры по плечам и длине рукава.",
    "Есть ли сертификат на материал?",
]

_SPAM_TEXTS: list[str] = [
    "Лучший магазин!!! Пишите в телеграм, скидка 90% только сегодня!!!",
    "Купите дешевле у нас, ссылка в профиле, доставка бесплатно!",
    "Отличный товар, отличный товар, отличный товар, заказывайте у нас!",
]

_AUTHORS = [
    "Мария", "Алексей", "Ольга", "Дмитрий", "Ирина", "Сергей",
    "Наталья", "Павел", "Екатерина", "Андрей", "Юлия", "Михаил",
]


def build_mock_data() -> tuple[list[Marketplace], list[Product], list[Review]]:
    rng = random.Random(42)
    now = datetime.now(timezone.utc).replace(microsecond=0)

    marketplaces = [
        Marketplace(id=1, name="Ozon", base_url="https://mock-ozon.example"),
        Marketplace(id=2, name="Wildberries", base_url="https://mock-wb.example"),
        Marketplace(id=3, name="Яндекс Маркет", base_url="https://mock-ym.example"),
    ]

    products = [
        Product(id=1, marketplace_id=1, external_id="MOCK-1001", name="Куртка зимняя Aurora", url="https://mock-ozon.example/products/1001", own=True),
        Product(id=2, marketplace_id=2, external_id="MOCK-1002", name="Рюкзак городской Trail 20", url="https://mock-wb.example/products/1002", own=True),
        Product(id=3, marketplace_id=3, external_id="MOCK-1003", name="Термос стальной Keep 0.5", url="https://mock-ym.example/products/1003", own=True),
        Product(id=4, marketplace_id=1, external_id="MOCK-2001", name="Куртка зимняя Nord Peak", url="https://mock-ozon.example/products/2001", own=False),
        Product(id=5, marketplace_id=2, external_id="MOCK-2002", name="Куртка пуховая Siberian", url="https://mock-wb.example/products/2002", own=False),
        Product(id=6, marketplace_id=2, external_id="MOCK-2003", name="Рюкзак Urban Pack 25", url="https://mock-wb.example/products/2003", own=False),
        Product(id=7, marketplace_id=3, external_id="MOCK-2004", name="Термос Thermo Pro 0.6", url="https://mock-ym.example/products/2004", own=False),
    ]

    marketplace_by_id = {m.id: m for m in marketplaces}
    own_products = [p for p in products if p.own]
    competitor_products = [p for p in products if not p.own]

    reviews: list[Review] = []
    review_id = 1

    def add_review(product: Product, *, kind: str, author: str, text: str, rating: int | None,
                   sentiment: Sentiment, themes: list[Theme], suspicious: bool = False) -> None:
        nonlocal review_id
        days_ago = rng.randint(0, 89)
        published_at = now - timedelta(days=days_ago, hours=rng.randint(0, 23), minutes=rng.randint(0, 59))
        reviews.append(
            Review(
                id=review_id,
                product_id=product.id,
                external_id=f"{product.external_id}-R{review_id}",
                kind=kind,
                author=author,
                text=text,
                rating=rating,
                published_at=published_at,
                sentiment=sentiment,
                themes=themes,
                suspicious=suspicious,
                product_name=product.name,
                marketplace=marketplace_by_id[product.marketplace_id].name,
                competitor=None if product.own else product.name,
            )
        )
        review_id += 1

    # Own products get more reviews than competitors.
    for product in products:
        count = rng.randint(18, 28) if product.own else rng.randint(8, 14)
        for _ in range(count):
            roll = rng.random()
            author = rng.choice(_AUTHORS)
            if roll < 0.05:
                add_review(
                    product, kind="review", author=author, text=rng.choice(_SPAM_TEXTS),
                    rating=rng.choice([5, 5, 1]), sentiment=Sentiment.NEUTRAL,
                    themes=["спам"], suspicious=True,
                )
            elif roll < 0.17:
                add_review(
                    product, kind="question", author=author, text=rng.choice(_QUESTIONS),
                    rating=None, sentiment=Sentiment.NEUTRAL, themes=["вопрос"],
                )
            else:
                text, sentiment, themes, rating = rng.choice(_REVIEW_TEMPLATES)
                add_review(
                    product, kind="review", author=author, text=text,
                    rating=rating, sentiment=sentiment, themes=list(themes),
                )

    reviews.sort(key=lambda r: r.published_at, reverse=True)
    return marketplaces, products, reviews
