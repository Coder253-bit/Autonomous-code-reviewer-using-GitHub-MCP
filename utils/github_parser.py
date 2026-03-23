from urllib.parse import urlparse

def parse_github_url(pr_url: str):
    """
    Extract owner, repo, and pull_number from GitHub PR URL.

    Example:
    https://github.com/owner/repo/pull/123
    """

    parsed = urlparse(pr_url)

    path_parts = parsed.path.strip("/").split("/")

    # Expected format: owner/repo/pull/123
    if len(path_parts) < 4 or path_parts[2] != "pull":
        raise ValueError(f"Invalid GitHub PR URL: {pr_url}")

    owner = path_parts[0]
    repo = path_parts[1]

    try:
        pull_number = int(path_parts[3])
    except ValueError:
        raise ValueError("Pull request number must be an integer")

    return owner, repo, pull_number
