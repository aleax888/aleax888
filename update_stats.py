"""
Generates GitHub statistics (commits, languages, account totals, and activity
highlights) and renders them across five SVG widgets.

Requires in the .env:
    GITHUB_USERNAME=your_username
    GITHUB_TOKEN=ghp_xxx   (classic token: repo + read:user for private repos
                            and contributions; must belong to GITHUB_USERNAME)

Repository and language statistics include owned non-fork repositories visible
to the token, both public and private. Commit totals use GitHub's contribution
counts, including private commits accessible to the token. In GitHub Actions,
store the token in the STATS_GH_TOKEN repository secret.

This file is only the orchestrator: all the logic lives in the `stats/`
package (config, GitHub client, aggregation, chart layout, and SVG
rendering).
"""
from pathlib import Path

from stats.aggregator import StatsAggregator
from stats.config import Config
from stats.github_client import GitHubClient
from stats.renderer import SvgRenderer

ROOT = Path(__file__).resolve().parent


def main() -> None:
    config = Config.from_env(ROOT)
    client = GitHubClient(config.token)
    aggregator = StatsAggregator()

    print(f"Fetching GitHub data for @{config.username}...")

    user = client.get_user_overview(config.username)
    repos = client.get_all_repositories(config.username)
    recent_commits_by_day = client.get_recent_commits_by_day(config.username)

    created_year = int(user["createdAt"][:4])
    contributions_by_year = client.get_contributions_by_year(config.username, created_year)

    stats = aggregator.build(user, repos, contributions_by_year, recent_commits_by_day)

    renderer = SvgRenderer(config.assets_dir)
    rendered = renderer.render(stats)

    print(
        f"Updated {len(rendered)} GitHub stats SVGs: {stats['commits_total']} commits, "
        f"{stats['repositories']} repositories, {len(stats['top_languages'])} languages."
    )


if __name__ == "__main__":
    main()
