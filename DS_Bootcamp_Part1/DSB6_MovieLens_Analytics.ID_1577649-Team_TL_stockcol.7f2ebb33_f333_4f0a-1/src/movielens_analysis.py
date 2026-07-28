"""
MovieLens Analytics module.
Uses only first 1000 rows from each dataset file.
"""
import csv
import os
import re
import statistics
from collections import OrderedDict
from datetime import datetime

# Optional imports for Links (IMDB parsing)
try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None


def _read_csv_first_n(path, n=1000):
    """Read first n data rows from CSV file. Returns list of dicts (header as keys)."""
    rows = []
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= n:
                    break
                rows.append(row)
    except (OSError, IOError):
        return []
    return rows


def _path_to_file(base_path, filename):
    """Resolve path: if base_path is dir, return base_path/filename; else base_path."""
    if os.path.isdir(base_path):
        return os.path.join(base_path, filename)
    return base_path


class Movies:
    """
    Analyzing data from movies.csv
    """
    def __init__(self, path_to_the_file):
        path = _path_to_file(path_to_the_file, 'movies.csv')
        self._rows = _read_csv_first_n(path, 1000)
        self._id_to_title = {}
        for row in self._rows:
            try:
                mid = int(row.get('movieId', row.get('movieID', 0)))
                self._id_to_title[mid] = row.get('title', '')
            except (ValueError, KeyError):
                pass

    def dist_by_release(self):
        """
        The method returns a dict or an OrderedDict where the keys are years and the values are counts.
        You need to extract years from the titles. Sort it by counts descendingly.
        """
        year_counts = {}
        for row in self._rows:
            title = row.get('title', '')
            match = re.search(r'\((\d{4})\)', title)
            if match:
                year = int(match.group(1))
                year_counts[year] = year_counts.get(year, 0) + 1
        sorted_items = sorted(year_counts.items(), key=lambda x: (-x[1], x[0]))
        return OrderedDict(sorted_items)

    def dist_by_genres(self):
        """
        The method returns a dict where the keys are genres and the values are counts.
        Sort it by counts descendingly.
        """
        genre_counts = {}
        for row in self._rows:
            genres_str = row.get('genres', '')
            if not genres_str or genres_str.strip().lower() == '(no genres listed)':
                continue
            for g in genres_str.split('|'):
                g = g.strip()
                if g:
                    genre_counts[g] = genre_counts.get(g, 0) + 1
        return dict(sorted(genre_counts.items(), key=lambda x: (-x[1], x[0])))

    def most_genres(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the number of genres of the movie. Sort it by numbers descendingly.
        """
        movie_genre_count = {}
        for row in self._rows:
            title = row.get('title', '')
            genres_str = row.get('genres', '')
            if not genres_str or genres_str.strip().lower() == '(no genres listed)':
                count = 0
            else:
                count = len([x for x in genres_str.split('|') if x.strip()])
            if title:
                movie_genre_count[title] = count
        sorted_items = sorted(movie_genre_count.items(), key=lambda x: (-x[1], x[0]))[:n]
        return dict(sorted_items)

    def get_title(self, movie_id):
        """Return movie title by movieId (for use by other classes)."""
        try:
            return self._id_to_title.get(int(movie_id), '')
        except (ValueError, TypeError):
            return ''

    def get_all_titles(self):
        return dict(self._id_to_title)

    def total_movies(self):
        """Bonus: total number of movies in the dataset."""
        return len(self._rows)

    def top_year_by_releases(self):
        """Bonus: (year, count) for the year with the most releases. If tie, smallest year first."""
        d = self.dist_by_release()
        if not d:
            return (None, 0)
        return max(d.items(), key=lambda x: (x[1], -x[0]))

    def summary_peak_year(self):
        """Return formatted string: Historical Peak line (year with most releases)."""
        year, count = self.top_year_by_releases()
        if year is None or count == 0:
            return ""
        return "The year {} stands out with {} movies in our sample.".format(year, count)

    def summary_dominant_genre(self):
        """Return formatted string: Dominant Genre line (genre appearing most often)."""
        d = self.dist_by_genres()
        if not d:
            return ""
        genre, count = next(iter(d.items()))
        return "'{}' takes the lead, appearing {} times.".format(genre, count)

    def summary_genre_bending(self, n):
        """Return formatted string: Genre-Bending Titles (movies with the most genres), bullet list."""
        d = self.most_genres(n)
        if not d:
            return ""
        lines = ["Genre-Bending Titles (movies with the most genres):"]
        for title, count in d.items():
            if count > 0:
                word = "genre" if count == 1 else "genres"
                lines.append(" - {}: {} {} combined!".format(title, count, word))
        return "\n".join(lines)

    def format_movies_output(self, n_genres=5):
        """Return block of formatted output: peak year, dominant genre, genre-bending titles (structured console format)."""
        w = 60
        line_eq = "=" * w
        line_sub = "-" * w
        label_w = 25
        lines = [line_eq, f"{'[1] CATALOG':^{w}}", line_eq, ""]
        year, count = self.top_year_by_releases()
        if year is not None and count is not None:
            lines.append("[1] CATALOG PEAK")
            lines.append(line_sub)
            lines.append(f"{'Peak year':<{label_w}} : {year}")
            lines.append(f"{'Movies released':<{label_w}} : {count}")
            lines.append("")
        d_genre = self.dist_by_genres()
        if d_genre:
            genre, g_count = next(iter(d_genre.items()))
            lines.append("DOMINANT GENRE")
            lines.append(line_sub)
            lines.append(f"{'Genre':<{label_w}} : {genre}")
            lines.append(f"{'Count':<{label_w}} : {g_count}")
            lines.append("")
        d_multi = self.most_genres(n_genres)
        if d_multi:
            lines.append("GENRE-BENDING TITLES")
            lines.append(line_sub)
            for title, n in d_multi.items():
                if n > 0:
                    lines.append(f"{title:<{label_w}} : {n} genres")
            lines.append("")
        lines.append(line_eq)
        return "\n".join(lines)


class Tags:
    """
    Analyzing data from tags.csv
    """
    def __init__(self, path_to_the_file):
        path = _path_to_file(path_to_the_file, 'tags.csv')
        self._rows = _read_csv_first_n(path, 1000)

    def most_words(self, n):
        """
        The method returns top-n tags with most words inside. It is a dict
        where the keys are tags and the values are the number of words inside the tag.
        Drop the duplicates. Sort it by numbers descendingly.
        """
        tag_words = {}
        seen = set()
        for row in self._rows:
            tag = (row.get('tag') or '').strip()
            if not tag or tag in seen:
                continue
            seen.add(tag)
            words = len(tag.split())
            tag_words[tag] = words
        sorted_items = sorted(tag_words.items(), key=lambda x: (-x[1], x[0]))[:n]
        return dict(sorted_items)

    def longest(self, n):
        """
        The method returns top-n longest tags in terms of the number of characters.
        It is a list of the tags. Drop the duplicates. Sort it by numbers descendingly.
        """
        tag_len = {}
        seen = set()
        for row in self._rows:
            tag = (row.get('tag') or '').strip()
            if not tag or tag in seen:
                continue
            seen.add(tag)
            tag_len[tag] = len(tag)
        sorted_tags = sorted(tag_len.items(), key=lambda x: (-x[1], x[0]))[:n]
        return [t[0] for t in sorted_tags]

    def most_words_and_longest(self, n):
        """
        The method returns the intersection between top-n tags with most words inside and
        top-n longest tags in terms of the number of characters.
        Drop the duplicates. It is a list of the tags.
        """
        top_words = set(self.most_words(n).keys())
        top_long = set(self.longest(n))
        inter = top_words & top_long
        return sorted(inter)

    def most_popular(self, n):
        """
        The method returns the most popular tags.
        It is a dict where the keys are tags and the values are the counts.
        Drop the duplicates. Sort it by counts descendingly.
        """
        tag_counts = {}
        for row in self._rows:
            tag = (row.get('tag') or '').strip()
            if tag:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        sorted_items = sorted(tag_counts.items(), key=lambda x: (-x[1], x[0]))[:n]
        return dict(sorted_items)

    def tags_with(self, word):
        """
        The method returns all unique tags that include the word given as the argument.
        Drop the duplicates. It is a list of the tags. Sort it by tag names alphabetically.
        """
        word = (word or '').strip().lower()
        if not word:
            return []
        seen = set()
        result = []
        for row in self._rows:
            tag = (row.get('tag') or '').strip()
            if tag and word in tag.lower() and tag not in seen:
                seen.add(tag)
                result.append(tag)
        return sorted(result)

    def total_tag_applications(self):
        """Bonus: total number of tag applications (rows) in the dataset."""
        return len(self._rows)


class Links:
    """
    Analyzing data from links.csv
    """
    def __init__(self, path_to_the_file):
        path = _path_to_file(path_to_the_file, 'links.csv')
        self._rows = _read_csv_first_n(path, 1000)
        self._movie_to_imdb = {}
        self._movies_obj = None
        for row in self._rows:
            try:
                mid = int(row.get('movieId', row.get('movieID', 0)))
                imdb = row.get('imdbId', '')
                if isinstance(imdb, str) and imdb.isdigit():
                    imdb = int(imdb)
                if imdb != '' and imdb is not None:
                    self._movie_to_imdb[mid] = int(imdb)
            except (ValueError, KeyError, TypeError):
                pass

    def set_movies(self, movies_obj):
        """Set Movies instance for resolving movie titles."""
        self._movies_obj = movies_obj

    def _fetch_imdb_page(self, imdb_id):
        """Fetch one IMDB title page and return BeautifulSoup or None."""
        if not requests or not BeautifulSoup:
            return None
        try:
            url = 'https://www.imdb.com/title/tt{:07d}/'.format(imdb_id)
            resp = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            if resp.status_code != 200:
                return None
            return BeautifulSoup(resp.text, 'html.parser')
        except Exception:
            return None

    def _parse_imdb_fields(self, soup, fields):
        """Parse requested fields from IMDB page. Returns dict field_name -> value."""
        result = {}
        if not soup:
            return result
        text = soup.get_text()
        for f in fields:
            f_lower = (f or '').strip().lower()
            if 'director' in f_lower:
                for li in soup.select('li[data-testid="title-pc-principal-credit"]'):
                    if 'Director' in li.get_text():
                        a = li.find('a')
                        if a:
                            result[f] = a.get_text().strip()
                        break
                if f not in result:
                    result[f] = ''
            elif 'budget' in f_lower:
                m = re.search(r'Budget\s*[–\-]\s*([^\n]+)', text)
                if m:
                    result[f] = m.group(1).strip()
                else:
                    result[f] = ''
            elif 'gross' in f_lower or 'worldwide' in f_lower:
                m = re.search(r'Gross worldwide\s*[–\-]\s*([^\n]+)', text)
                if m:
                    result[f] = m.group(1).strip()
                else:
                    result[f] = ''
            elif 'runtime' in f_lower:
                m = re.search(r'(\d+)\s*h\s*(\d+)\s*m|Runtime\s*[–\-]\s*(\d+)\s*min', text, re.I)
                if m:
                    if m.lastindex >= 3 and m.group(3):
                        result[f] = int(m.group(3))
                    elif m.lastindex >= 2:
                        h = int(m.group(1) or 0)
                        m_ = int(m.group(2) or 0)
                        result[f] = h * 60 + m_
                    else:
                        result[f] = ''
                else:
                    m2 = re.search(r'(\d+)\s*h\s*(\d+)\s*m', text, re.I)
                    if m2:
                        result[f] = int(m2.group(1) or 0) * 60 + int(m2.group(2) or 0)
                    else:
                        result[f] = ''
            else:
                result[f] = ''
        return result

    def get_imdb(self, list_of_movies, list_of_fields):
        """
        The method returns a list of lists [movieId, field1, field2, field3, ...] for the list of movies given as the argument (movieId).
        The values should be parsed from the IMDB webpages of the movies.
        Sort it by movieId descendingly.
        """
        try:
            list_of_movies = list(list_of_movies)
            list_of_fields = list(list_of_fields) if list_of_fields else []
            result = []
            for mid in list_of_movies:
                try:
                    mid = int(mid)
                except (ValueError, TypeError):
                    continue
                imdb_id = self._movie_to_imdb.get(mid)
                if imdb_id is None:
                    continue
                soup = self._fetch_imdb_page(imdb_id)
                parsed = self._parse_imdb_fields(soup, list_of_fields)
                row = [mid] + [parsed.get(f, '') for f in list_of_fields]
                result.append(row)
            result.sort(key=lambda x: -x[0])
            return result
        except Exception:
            return []

    def _get_imdb_cache_for_links(self, list_of_fields, max_movies=80):
        """Build cache of IMDB data for movies in links (limited to max_movies to avoid too many requests)."""
        movie_ids = list(self._movie_to_imdb.keys())[:max_movies]
        try:
            return self.get_imdb(movie_ids, list_of_fields)
        except Exception:
            return []

    def _parse_budget(self, s):
        """Extract numeric value from budget string (e.g. '$30,000,000')."""
        if not s:
            return None
        s = re.sub(r'[^\d.]', '', s)
        try:
            return int(s) if s else None
        except ValueError:
            return None

    def _parse_gross(self, s):
        """Extract numeric value from gross string."""
        if not s:
            return None
        s = re.sub(r'[^\d.]', '', s)
        try:
            return int(s) if s else None
        except ValueError:
            return None

    def top_directors(self, n):
        """
        The method returns a dict with top-n directors where the keys are directors and
        the values are numbers of movies created by them. Sort it by numbers descendingly.
        """
        try:
            fields = ['Director']
            cache = self._get_imdb_cache_for_links(fields)
            director_counts = {}
            for row in cache:
                if len(row) < 2:
                    continue
                director = (row[1] or '').strip()
                if director:
                    director_counts[director] = director_counts.get(director, 0) + 1
            sorted_items = sorted(director_counts.items(), key=lambda x: (-x[1], x[0]))[:n]
            return dict(sorted_items)
        except Exception:
            return {}

    def most_expensive(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their budgets. Sort it by budgets descendingly.
        """
        try:
            fields = ['Budget']
            cache = self._get_imdb_cache_for_links(fields)
            movie_budget = []
            for row in cache:
                if len(row) < 2:
                    continue
                mid, budget_str = row[0], row[1]
                b = self._parse_budget(str(budget_str))
                if b is not None and b > 0:
                    title = self._movies_obj.get_title(mid) if self._movies_obj else str(mid)
                    if title:
                        movie_budget.append((title, b))
            movie_budget.sort(key=lambda x: (-x[1], x[0]))
            return dict(movie_budget[:n])
        except Exception:
            return {}

    def most_profitable(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the difference between cumulative worldwide gross and budget.
        Sort it by the difference descendingly.
        """
        try:
            fields = ['Budget', 'Cumulative Worldwide Gross']
            cache = self._get_imdb_cache_for_links(fields)
            movie_profit = []
            for row in cache:
                if len(row) < 3:
                    continue
                mid, budget_str, gross_str = row[0], row[1], row[2]
                b = self._parse_budget(str(budget_str)) or 0
                g = self._parse_gross(str(gross_str)) or 0
                diff = g - b
                title = self._movies_obj.get_title(mid) if self._movies_obj else str(mid)
                if title:
                    movie_profit.append((title, diff))
            movie_profit.sort(key=lambda x: (-x[1], x[0]))
            return dict(movie_profit[:n])
        except Exception:
            return {}

    def longest(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their runtime. If there are more than one version – choose any.
        Sort it by runtime descendingly.
        """
        try:
            fields = ['Runtime']
            cache = self._get_imdb_cache_for_links(fields)
            movie_runtime = []
            for row in cache:
                if len(row) < 2:
                    continue
                mid, rt = row[0], row[1]
                if isinstance(rt, int) and rt > 0:
                    runtime = rt
                else:
                    try:
                        runtime = int(rt) if rt else 0
                    except (ValueError, TypeError):
                        continue
                if runtime > 0:
                    title = self._movies_obj.get_title(mid) if self._movies_obj else str(mid)
                    if title:
                        movie_runtime.append((title, runtime))
            movie_runtime.sort(key=lambda x: (-x[1], x[0]))
            return dict(movie_runtime[:n])
        except Exception:
            return {}

    def top_cost_per_minute(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the budgets divided by their runtime. The values should be rounded to 2 decimals.
        Sort it by the division descendingly.
        """
        try:
            fields = ['Budget', 'Runtime']
            cache = self._get_imdb_cache_for_links(fields)
            movie_cost = []
            for row in cache:
                if len(row) < 3:
                    continue
                mid, budget_str, rt = row[0], row[1], row[2]
                b = self._parse_budget(str(budget_str))
                if isinstance(rt, int):
                    runtime = rt
                else:
                    try:
                        runtime = int(rt) if rt else 0
                    except (ValueError, TypeError):
                        runtime = 0
                if b and b > 0 and runtime > 0:
                    cost = round(b / runtime, 2)
                    title = self._movies_obj.get_title(mid) if self._movies_obj else str(mid)
                    if title:
                        movie_cost.append((title, cost))
            movie_cost.sort(key=lambda x: (-x[1], x[0]))
            return dict(movie_cost[:n])
        except Exception:
            return {}

    def total_links(self):
        """Bonus: number of movie links (with IMDB id) in the dataset."""
        return len(self._movie_to_imdb)


class Ratings:
    """
    Analyzing data from ratings.csv
    """
    def __init__(self, path_to_the_file):
        path_ratings = _path_to_file(path_to_the_file, 'ratings.csv')
        path_movies = _path_to_file(path_to_the_file, 'movies.csv')
        self._ratings = _read_csv_first_n(path_ratings, 1000)
        self._movies_rows = _read_csv_first_n(path_movies, 1000)
        self._id_to_title = {}
        for row in self._movies_rows:
            try:
                mid = int(row.get('movieId', row.get('movieID', 0)))
                self._id_to_title[mid] = row.get('title', '')
            except (ValueError, KeyError):
                pass
        self.movies = self.Movies(self)
        self.users = self.Users(self)

    def total_ratings(self):
        """Bonus: total number of ratings in the dataset."""
        return len(self._ratings)

    def average_rating_overall(self):
        """Bonus: average rating across all ratings, rounded to 2 decimals."""
        if not self._ratings:
            return 0.0
        try:
            total = sum(float(r.get('rating', 0)) for r in self._ratings)
            return round(total / len(self._ratings), 2)
        except (ValueError, TypeError):
            return 0.0

    def format_voice_of_audience(self):
        """Return narrative block: Global Vibe, Timeline, Activity Insight (structured console format)."""
        w = 60
        line_eq = "=" * w
        line_sub = "-" * w
        label_w = 25
        lines = [line_eq, f"{'[2] VOICE OF THE AUDIENCE':^{w}}", line_eq, ""]
        rd = self.movies.dist_by_rating()
        if rd:
            most_common = max(rd, key=rd.get)
            lines.append("GLOBAL VIBE")
            lines.append(line_sub)
            lines.append(f"{'Most frequent rating':<{label_w}} : {most_common}")
            lines.append("")
        years_d = self.movies.dist_by_year()
        if years_d:
            years = list(years_d.keys())
            lines.append("TIMELINE")
            lines.append(line_sub)
            lines.append(f"{'Activity from year':<{label_w}} : {min(years)}")
            lines.append(f"{'Activity to year':<{label_w}} : {max(years)}")
            lines.append("")
        activity_d = self.users.dist_by_number_of_ratings()
        if activity_d is not None:
            lines.append("ACTIVITY INSIGHT")
            lines.append(line_sub)
            lines.append(f"{'Engagement levels':<{label_w}} : {len(activity_d)}")
            lines.append("")
        lines.append(line_eq)
        return "\n".join(lines)

    def format_hall_of_fame(self, n=5):
        """Return narrative block: Blockbusters (most rated) vs Hidden Gems (highest rated) (structured console format)."""
        w = 60
        line_eq = "=" * w
        line_sub = "-" * w
        label_w = 25
        lines = [line_eq, f"{'[3] HALL OF FAME':^{w}}", line_eq, ""]
        blockbusters = self.movies.top_by_num_of_ratings(n)
        if blockbusters:
            lines.append("BLOCKBUSTERS (MOST RATED)")
            lines.append(line_sub)
            for title, count in blockbusters.items():
                lines.append(f"{title:<{label_w}} : {count} ratings")
            lines.append("")
        gems = self.movies.top_by_ratings(n, metric='average')
        if gems:
            lines.append("HIDDEN GEMS (HIGHEST AVERAGE RATING)")
            lines.append(line_sub)
            for title, avg in gems.items():
                lines.append(f"{title:<{label_w}} : {avg}")
            lines.append("")
        lines.append(line_eq)
        return "\n".join(lines)

    class Movies:
        def __init__(self, parent):
            self._parent = parent

        def dist_by_year(self):
            """
            The method returns a dict where the keys are years and the values are counts.
            Sort it by years ascendingly. You need to extract years from timestamps.
            """
            year_counts = {}
            for row in self._parent._ratings:
                ts = row.get('timestamp', '')
                try:
                    ts = int(ts)
                    year = datetime.utcfromtimestamp(ts).year
                    year_counts[year] = year_counts.get(year, 0) + 1
                except (ValueError, TypeError, OSError):
                    pass
            return dict(sorted(year_counts.items(), key=lambda x: x[0]))

        def dist_by_rating(self):
            """
            The method returns a dict where the keys are ratings and the values are counts.
            Sort it by ratings ascendingly.
            """
            rating_counts = {}
            for row in self._parent._ratings:
                r = row.get('rating', '')
                try:
                    r = float(r)
                    rating_counts[r] = rating_counts.get(r, 0) + 1
                except (ValueError, TypeError):
                    pass
            return dict(sorted(rating_counts.items(), key=lambda x: x[0]))

        def top_by_num_of_ratings(self, n):
            """
            The method returns top-n movies by the number of ratings.
            It is a dict where the keys are movie titles and the values are numbers.
            Sort it by numbers descendingly.
            """
            movie_counts = {}
            for row in self._parent._ratings:
                try:
                    mid = int(row.get('movieId', row.get('movieID', 0)))
                    movie_counts[mid] = movie_counts.get(mid, 0) + 1
                except (ValueError, KeyError):
                    pass
            with_titles = []
            for mid, count in movie_counts.items():
                title = self._parent._id_to_title.get(mid, '')
                if title:
                    with_titles.append((title, count))
            with_titles.sort(key=lambda x: (-x[1], x[0]))
            return dict(with_titles[:n])

        def top_by_ratings(self, n, metric='average'):
            """
            The method returns top-n movies by the average or median of the ratings.
            It is a dict where the keys are movie titles and the values are metric values.
            Sort it by metric descendingly. The values should be rounded to 2 decimals.
            """
            movie_ratings = {}
            for row in self._parent._ratings:
                try:
                    mid = int(row.get('movieId', row.get('movieID', 0)))
                    r = float(row.get('rating', 0))
                    if mid not in movie_ratings:
                        movie_ratings[mid] = []
                    movie_ratings[mid].append(r)
                except (ValueError, KeyError, TypeError):
                    pass
            agg = {}
            for mid, vals in movie_ratings.items():
                if metric == 'median':
                    v = statistics.median(vals)
                else:
                    v = statistics.mean(vals)
                title = self._parent._id_to_title.get(mid, '')
                if title:
                    agg[title] = round(v, 2)
            sorted_items = sorted(agg.items(), key=lambda x: (-x[1], x[0]))[:n]
            return dict(sorted_items)

        def top_controversial(self, n):
            """
            The method returns top-n movies by the variance of the ratings.
            It is a dict where the keys are movie titles and the values are the variances.
            Sort it by variance descendingly. The values should be rounded to 2 decimals.
            """
            movie_ratings = {}
            for row in self._parent._ratings:
                try:
                    mid = int(row.get('movieId', row.get('movieID', 0)))
                    r = float(row.get('rating', 0))
                    if mid not in movie_ratings:
                        movie_ratings[mid] = []
                    movie_ratings[mid].append(r)
                except (ValueError, KeyError, TypeError):
                    pass
            agg = {}
            for mid, vals in movie_ratings.items():
                if len(vals) < 2:
                    continue
                v = statistics.variance(vals)
                title = self._parent._id_to_title.get(mid, '')
                if title:
                    agg[title] = round(v, 2)
            sorted_items = sorted(agg.items(), key=lambda x: (-x[1], x[0]))[:n]
            return dict(sorted_items)

    class Users(Movies):
        """
        Distribution of users by number of ratings, by average/median ratings, and top-n by variance.
        """
        def dist_by_number_of_ratings(self):
            """Distribution of users by the number of ratings made by them. Keys = count of ratings, values = number of users."""
            user_counts = {}
            for row in self._parent._ratings:
                try:
                    uid = int(row.get('userId', row.get('userId', 0)))
                    user_counts[uid] = user_counts.get(uid, 0) + 1
                except (ValueError, KeyError):
                    pass
            dist = {}
            for c in user_counts.values():
                dist[c] = dist.get(c, 0) + 1
            return dict(sorted(dist.items(), key=lambda x: x[0]))

        def dist_by_rating(self, metric='average'):
            """Distribution of users by average or median of their ratings. Keys = metric value (rounded), values = count of users."""
            user_ratings = {}
            for row in self._parent._ratings:
                try:
                    uid = int(row.get('userId', row.get('userId', 0)))
                    r = float(row.get('rating', 0))
                    if uid not in user_ratings:
                        user_ratings[uid] = []
                    user_ratings[uid].append(r)
                except (ValueError, KeyError, TypeError):
                    pass
            user_agg = {}
            for uid, vals in user_ratings.items():
                if metric == 'median':
                    v = statistics.median(vals)
                else:
                    v = statistics.mean(vals)
                user_agg[uid] = round(v, 2)
            dist = {}
            for v in user_agg.values():
                dist[v] = dist.get(v, 0) + 1
            return dict(sorted(dist.items(), key=lambda x: x[0]))

        def top_controversial(self, n):
            """Top-n users with the biggest variance of their ratings."""
            user_ratings = {}
            for row in self._parent._ratings:
                try:
                    uid = int(row.get('userId', row.get('userId', 0)))
                    r = float(row.get('rating', 0))
                    if uid not in user_ratings:
                        user_ratings[uid] = []
                    user_ratings[uid].append(r)
                except (ValueError, KeyError, TypeError):
                    pass
            user_var = {}
            for uid, vals in user_ratings.items():
                if len(vals) >= 2:
                    user_var[uid] = round(statistics.variance(vals), 2)
            sorted_items = sorted(user_var.items(), key=lambda x: (-x[1], x[0]))[:n]
            return dict(sorted_items)


class Tests:
    """
    Tests for module classes. Run via pytest from test_movielens_analysis.py.
    """
    pass


if __name__ == "__main__":
    pass
