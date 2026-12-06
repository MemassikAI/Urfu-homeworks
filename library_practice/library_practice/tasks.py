
import os
import django
import sqlite3
import json

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()

from library.models import AvailableTable, Book, BookCopy, BookSelection


def main():

    print("Книг в общем каталоге:", Book.objects.count())

    # Задание 1.2 — книги Толстого
    books1 = list(
        Book.objects.filter(author__icontains="Толстой")
        .order_by("id")
        .values("id", "title")
    )
    print("\n1. Книги Толстого:")
    print(books1)

    # Задание 2.4 — пять книг от Я до А
    books2 = list(
        Book.objects.order_by("-title", "id")
        .values("id", "title")[:5]
    )
    print("\n2. Пять книг от Я до А:")
    print(books2)

    # Задание 3.2 — повести
    books3 = list(
        BookCopy.objects.filter(book__genre__icontains="повест")
        .order_by("book_id")
        .values("book_id", "book__title", "available_copies")
    )
    print("\n3. Повести:")
    print(books3)

    # Задание 4.1 — книги до 1850 года
    count = Book.objects.filter(publication_year__lt=1850).count()
    print("\n4. Книг до 1850 года:", count)

    # Задание 5.2 — прочитанные книги
    for book_id in [13, 7, 26]:
        BookSelection.objects.get_or_create(book_id=book_id)
    books5 = list(
        BookSelection.objects.values_list("book_id", flat=True)
    )
    print("\n5. ID книг в личной подборке:")
    print(books5)

    # Сохранение пяти результатов в SQLite
    results = [books1, books2, books3, count, books5]

    connection = sqlite3.connect("results.sqlite3")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            task_no INTEGER PRIMARY KEY,
            result_json TEXT NOT NULL
        )
    """)

    for number, result in enumerate(results, start=1):
        cursor.execute(
            """
            INSERT OR REPLACE INTO results (task_no, result_json)
            VALUES (?, ?)
            """,
            (number, json.dumps(result, ensure_ascii=False))
        )

    connection.commit()

    print("\nСохранённые результаты:")
    cursor.execute("SELECT * FROM results ORDER BY task_no")
    print(cursor.fetchall())

    connection.close()


if __name__ == "__main__":
    main()
