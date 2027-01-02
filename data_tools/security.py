# Maximum number of characters in a user question
MAX_QUERY_LENGTH = 500


# Validate user questions
def validate_query(query):

    if not isinstance(query, str):
        return False, "Query must be text."

    query = query.strip()

    if not query:
        return False, "Query cannot be empty."

    if len(query) > MAX_QUERY_LENGTH:
        return False, "Query is too long."

    return True, "Query accepted."