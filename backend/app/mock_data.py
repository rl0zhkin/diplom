"""Deterministic mock data for marketplaces, products and reviews. No network access."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from app.schemas import (
    Marketplace,
    OwnProductSummary,
    Product,
    Review,
    Sentiment,
)

Theme = str

# Precomputed mock cards for own products (UC-13). Values are hardcoded, not calculated.
_MOCK_PRODUCT_STATS: dict[int, tuple[float, int, int]] = {
    1: (4.7, 128, 14),
    2: (4.2, 96, 9),
    3: (4.5, 74, 11),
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


# Category of a product by its name: jacket, backpack or thermos.
def _product_category(product: Product) -> str:
    name = product.name.lower()
    if "куртка" in name:
        return "jacket"
    if "рюкзак" in name:
        return "backpack"
    if "термос" in name:
        return "thermos"
    return "other"


# (text, sentiment, themes, rating) per product category.
_REVIEW_TEMPLATES: dict[str, list[tuple[str, Sentiment, list[Theme], int]]] = {
    "jacket": [
        ("Отличная куртка, тепло даже в сильный мороз. Швы ровные, материал плотный.", Sentiment.POSITIVE, ["качество"], 5),
        ("Куртка села по размеру, рукава не короткие. Доставка в срок.", Sentiment.POSITIVE, ["размер", "доставка"], 5),
        ("Цена приятная, но цвет немного отличается от фото на сайте.", Sentiment.NEUTRAL, ["цена", "внешний вид"], 4),
        ("Ожидал большего. Ткань тонкая, швы расходятся после недели носки.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Доставка задержалась на пять дней, курьер не предупредил. Сама куртка неплохая.", Sentiment.NEGATIVE, ["доставка"], 2),
        ("Пришёл брак: сломанная молния. За возврат деньги вернули, но осадок остался.", Sentiment.NEGATIVE, ["качество", "брак"], 1),
        ("Размер маломерит на два пункта, пришлось заказывать заново.", Sentiment.NEGATIVE, ["размер"], 2),
        ("Цена выросла почти на треть за месяц, теперь покупать невыгодно.", Sentiment.NEGATIVE, ["цена"], 1),
        ("Упаковано отлично, в пузырчатой плёнке, ничего не поцарапалось.", Sentiment.POSITIVE, ["упаковка"], 5),
        ("Молния крепкая, швы аккуратные, в мороз комфортно.", Sentiment.POSITIVE, ["качество", "комфорт"], 5),
        ("Запах химии от ткани не выветривается уже вторую неделю.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Цвет яркий, как на фото. Доволен покупкой.", Sentiment.POSITIVE, ["внешний вид"], 5),
        ("Куртка лёгкая, удобно носить весь день.", Sentiment.POSITIVE, ["комфорт"], 5),
        ("Доставка быстрая, курьер позвонил заранее.", Sentiment.POSITIVE, ["доставка"], 5),
        ("В целом неплохо, но молния заедает.", Sentiment.NEUTRAL, ["качество"], 3),
        ("Повторно заказал эту же куртку для подарка, качество стабильное.", Sentiment.POSITIVE, ["качество"], 5),
        ("Дорого для такой куртки, ожидал большего.", Sentiment.NEGATIVE, ["цена", "качество"], 2),
        ("Ткань промокает в дождь, хотя заявлена как водоотталкивающая.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Хорошая куртка, буду заказывать ещё.", Sentiment.POSITIVE, ["качество"], 5),
    ],
    "backpack": [
        ("Хороший рюкзак за свои деньги. Вмещает ноутбук и всё нужное на день.", Sentiment.POSITIVE, ["цена", "качество"], 5),
        ("Отличный рюкзак, спина не устаёт даже в поездке с полной загрузкой.", Sentiment.POSITIVE, ["комфорт", "качество"], 5),
        ("Ноутбук 15 дюймов влезает вместе с папкой. Доставка в срок.", Sentiment.POSITIVE, ["размер", "доставка"], 5),
        ("Цена приятная, но цвет немного отличается от фото на сайте.", Sentiment.NEUTRAL, ["цена", "внешний вид"], 4),
        ("Лямки тонкие, режут плечи, если положить больше пары килограммов.", Sentiment.NEGATIVE, ["качество", "комфорт"], 2),
        ("Пришёл брак: разошёлся шов на молнии. Деньги вернули, но осадок остался.", Sentiment.NEGATIVE, ["качество", "брак"], 1),
        ("Ожидал большего. Ткань тонкая, после недели носки появились потёртости.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Цена выросла почти на треть за месяц, теперь покупать невыгодно.", Sentiment.NEGATIVE, ["цена"], 1),
        ("Упаковано отлично, в пузырчатой плёнке, ничего не поцарапалось.", Sentiment.POSITIVE, ["упаковка"], 5),
        ("Запах химии от ткани не выветривается уже вторую неделю.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Цвет яркий, как на фото. Доволен покупкой.", Sentiment.POSITIVE, ["внешний вид"], 5),
        ("Рюкзак лёгкий, удобно носить весь день.", Sentiment.POSITIVE, ["комфорт"], 5),
        ("Доставка быстрая, курьер позвонил заранее.", Sentiment.POSITIVE, ["доставка"], 5),
        ("В целом неплохо, но молния заедает.", Sentiment.NEUTRAL, ["качество"], 3),
        ("Повторно заказал этот же рюкзак для подарка, качество стабильное.", Sentiment.POSITIVE, ["качество"], 5),
        ("Дорого для такого рюкзака, ожидал большего.", Sentiment.NEGATIVE, ["цена", "качество"], 2),
        ("Дно быстро промокло, хотя ткань заявлена как водоотталкивающая.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Хорошая покупка, буду заказывать ещё.", Sentiment.POSITIVE, ["качество"], 5),
    ],
    "thermos": [
        ("Термос держит тепло весь день, кофе утром ещё горячий вечером.", Sentiment.POSITIVE, ["качество"], 5),
        ("Крышка закрывается плотно, в сумке ничего не протекло.", Sentiment.POSITIVE, ["качество"], 5),
        ("Объём как раз на пару чашек, влезает в подстаканник в машине.", Sentiment.POSITIVE, ["размер"], 5),
        ("Цена приятная, но цвет немного отличается от фото на сайте.", Sentiment.NEUTRAL, ["цена", "внешний вид"], 4),
        ("Ожидал большего. Через два часа вода уже еле тёплая.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Доставка задержалась на пять дней, курьер не предупредил. Сам термос неплохой.", Sentiment.NEGATIVE, ["доставка"], 2),
        ("Пришёл брак: скол на корпусе и помятая крышка. Деньги вернули, но осадок остался.", Sentiment.NEGATIVE, ["качество", "брак"], 1),
        ("Цена выросла почти на треть за месяц, теперь покупать невыгодно.", Sentiment.NEGATIVE, ["цена"], 1),
        ("Упаковано отлично, в пузырчатой плёнке, ничего не поцарапалось.", Sentiment.POSITIVE, ["упаковка"], 5),
        ("Внутри появилась ржавчина через месяц, хотя написано «нержавеющая сталь».", Sentiment.NEGATIVE, ["качество"], 1),
        ("Запах пластика от крышки не выветривается уже вторую неделю.", Sentiment.NEGATIVE, ["качество"], 2),
        ("Цвет яркий, как на фото. Доволен покупкой.", Sentiment.POSITIVE, ["внешний вид"], 5),
        ("Термос лёгкий, удобно носить весь день.", Sentiment.POSITIVE, ["комфорт"], 5),
        ("Доставка быстрая, курьер позвонил заранее.", Sentiment.POSITIVE, ["доставка"], 5),
        ("В целом неплохо, но крышка заедает при открывании.", Sentiment.NEUTRAL, ["качество"], 3),
        ("Повторно заказал этот же термос для подарка, качество стабильное.", Sentiment.POSITIVE, ["качество"], 5),
        ("Дорого для такого термоса, ожидал большего.", Sentiment.NEGATIVE, ["цена", "качество"], 2),
        ("Хорошая покупка, буду заказывать ещё.", Sentiment.POSITIVE, ["качество"], 5),
    ],
}

_QUESTIONS: dict[str, list[str]] = {
    "jacket": [
        "Можно ли стирать куртку в машинке?",
        "При какой температуре в ней комфортно?",
        "Подскажите замеры по плечам и длине рукава.",
        "Есть ли сертификат на материал?",
    ],
    "backpack": [
        "Влезет ли ноутбук 15 дюймов?",
        "Есть ли отделение для бутылки воды?",
        "Какая максимальная нагрузка у рюкзака?",
        "Есть ли гарантия на этот товар?",
    ],
    "thermos": [
        "Сколько часов термос держит тепло?",
        "Какая максимальная температура воды для термоса?",
        "Можно ли мыть термос в посудомоечной машине?",
        "Есть ли гарантия на этот товар?",
    ],
}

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
        category = _product_category(product)
        templates = _REVIEW_TEMPLATES.get(category, [])
        questions = _QUESTIONS.get(category, [])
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
            elif roll < 0.17 and questions:
                add_review(
                    product, kind="question", author=author, text=rng.choice(questions),
                    rating=None, sentiment=Sentiment.NEUTRAL, themes=["вопрос"],
                )
            elif templates:
                text, sentiment, themes, rating = rng.choice(templates)
                add_review(
                    product, kind="review", author=author, text=text,
                    rating=rating, sentiment=sentiment, themes=list(themes),
                )

    reviews.sort(key=lambda r: r.published_at, reverse=True)
    return marketplaces, products, reviews
