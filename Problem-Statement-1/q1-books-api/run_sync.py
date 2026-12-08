from app import service, database

if __name__ == "__main__":
    result = service.sync_books()
    print(result)
    print(f"\n{'ID':<4}{'Title':<50}{'Author':<30}{'Year'}")
    for b in database.list_books():
        print(f"{b['id']:<4}{b['title'][:48]:<50}{(b['author'] or '-')[:28]:<30}{b['publication_year'] or '-'}")
