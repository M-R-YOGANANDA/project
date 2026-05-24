def paginate_query(query, page, limit):
    page = max(int(page or 1), 1)
    limit = min(max(int(limit or 20), 1), 100)
    pagination = query.paginate(page=page, per_page=limit, error_out=False)
    return pagination.items, {
        "page": page,
        "limit": limit,
        "total": pagination.total,
        "pages": pagination.pages,
    }
