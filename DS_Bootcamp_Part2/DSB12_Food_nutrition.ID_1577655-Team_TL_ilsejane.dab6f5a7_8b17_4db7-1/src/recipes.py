"""Nutritionist domain logic + training/export helpers (recipes.ipynb)."""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
import warnings
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, mean_squared_error
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline

# FDA Daily Values / reference amounts for % DV (adults, general)
_DV_G = {
    "Protein": 50.0,
    "Total Carbohydrate": 275.0,
    "Total Fat": 78.0,
    "Dietary Fiber": 28.0,
    "Sodium": 2300.0,  # mg
    "Added Sugars": 50.0,
    "Vitamin D": 20.0,  # mcg
    "Calcium": 1300.0,  # mg
    "Iron": 18.0,  # mg
    "Potassium": 4700.0,  # mg
}

# Manual fallback: typical % DV per 100 g edible portion (when no FDC key).
_NUTRIENT_FALLBACK_PCT: dict[str, dict[str, float]] = {
    "milk": {"Protein": 16, "Total Carbohydrate": 4, "Total Fat": 8, "Calcium": 30, "Sodium": 6, "Potassium": 10},
    "honey": {"Total Carbohydrate": 30, "Total Fat": 0, "Sodium": 0, "Added Sugars": 55},
    "jam": {"Total Carbohydrate": 40, "Added Sugars": 50, "Sodium": 0},
    "egg": {"Protein": 24, "Total Fat": 20, "Iron": 10, "Vitamin D": 10},
    "butter": {"Total Fat": 24, "Sodium": 2},
    "cheese": {"Protein": 14, "Total Fat": 18, "Calcium": 28, "Sodium": 20},
    "salt": {"Sodium": 200},
    "sugar": {"Total Carbohydrate": 33, "Added Sugars": 70},
    "flour": {"Total Carbohydrate": 30, "Protein": 8, "Iron": 15},
    "rice": {"Total Carbohydrate": 24, "Protein": 5, "Iron": 6},
    "chicken": {"Protein": 43, "Total Fat": 8, "Iron": 8, "Potassium": 12},
    "beef": {"Protein": 45, "Total Fat": 18, "Iron": 25, "Potassium": 15},
    "pork": {"Protein": 38, "Total Fat": 22, "Iron": 8},
    "fish": {"Protein": 40, "Total Fat": 12, "Vitamin D": 25, "Potassium": 15},
    "salmon": {"Protein": 40, "Total Fat": 18, "Vitamin D": 50, "Potassium": 18},
    "tomato": {"Total Carbohydrate": 4, "Potassium": 10, "Vitamin D": 0, "Dietary Fiber": 6},
    "onion": {"Total Carbohydrate": 4, "Dietary Fiber": 5},
    "garlic": {"Total Carbohydrate": 3, "Sodium": 0},
    "potato": {"Total Carbohydrate": 18, "Potassium": 15, "Vitamin D": 0},
    "carrot": {"Total Carbohydrate": 6, "Vitamin D": 0, "Potassium": 6, "Dietary Fiber": 8},
    "apple": {"Total Carbohydrate": 10, "Dietary Fiber": 10, "Potassium": 4},
    "banana": {"Total Carbohydrate": 20, "Potassium": 16, "Dietary Fiber": 10},
    "lemon": {"Total Carbohydrate": 5, "Vitamin D": 0},
    "olive": {"Total Fat": 10, "Sodium": 8, "Iron": 10},
    "oil": {"Total Fat": 35, "Vitamin D": 0},
    "cream": {"Total Fat": 22, "Protein": 4, "Calcium": 10},
    "yogurt": {"Protein": 20, "Calcium": 30, "Total Carbohydrate": 10},
    "bread": {"Total Carbohydrate": 25, "Sodium": 25, "Iron": 20, "Protein": 10},
    "pasta": {"Total Carbohydrate": 22, "Protein": 8, "Iron": 12},
    "bean": {"Protein": 18, "Total Carbohydrate": 20, "Dietary Fiber": 40, "Potassium": 20, "Iron": 20},
    "lentil": {"Protein": 18, "Total Carbohydrate": 15, "Dietary Fiber": 35, "Iron": 20},
    "spinach": {"Protein": 6, "Iron": 18, "Potassium": 15, "Vitamin D": 0, "Dietary Fiber": 8},
    "parsley": {"Vitamin D": 0, "Iron": 18, "Potassium": 8},
    "basil": {"Vitamin D": 0},
    "mushroom": {"Protein": 6, "Potassium": 12, "Vitamin D": 2},
    "pepper": {"Vitamin D": 0, "Potassium": 6},
    "strawberry": {"Total Carbohydrate": 8, "Vitamin D": 0, "Added Sugars": 0},
    "blueberry": {"Total Carbohydrate": 9, "Dietary Fiber": 10},
    "almond": {"Total Fat": 35, "Protein": 18, "Calcium": 25, "Iron": 15},
    "walnut": {"Total Fat": 40, "Protein": 12, "Potassium": 8},
    "peanut": {"Protein": 25, "Total Fat": 35, "Potassium": 12},
    "chocolate": {"Total Carbohydrate": 20, "Added Sugars": 30, "Total Fat": 22, "Iron": 25},
    "coffee": {"Sodium": 0, "Potassium": 4},
    "tea": {"Sodium": 0},
    "wine": {"Total Carbohydrate": 3, "Sodium": 0},
}

_FDC_NUTRIENT_MAP = {
    1003: "Protein",
    1005: "Total Carbohydrate",
    1004: "Total Fat",
    1079: "Dietary Fiber",
    1093: "Sodium",
    1235: "Added Sugars",
    1114: "Vitamin D",
    1087: "Calcium",
    1089: "Iron",
    1092: "Potassium",
}

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SRC = _REPO_ROOT / "src"
_DATA = _SRC / "data"
_MATERIALS = _REPO_ROOT / "materials"
_EPICURIOUS_JSON = "full_format_recipes.json"
_MIN_JSON_BYTES = 4 * 1024 * 1024  # реальный файл ~35 МБ; отсечь битые/пустые
_LFS_SIGNATURE = b"version https://git-lfs.github.com/spec/v1"
# Служебные слова рецепта — не показывать в бонусе как «ингредиенты»
_MENU_TOKEN_SKIP = frozenset(
    {
        "cup", "cups", "tablespoon", "tablespoons", "teaspoon", "teaspoons", "tbsp", "tsp",
        "large", "medium", "small", "whole", "fresh", "dry", "chopped", "sliced", "diced",
        "room", "temperature", "purpose", "packed", "grated", "peeled", "divided", "stick",
        "sticks", "scant", "halved", "cored", "ground", "melted", "unsalted", "golden",
        "all", "each", "more", "thinly", "roughly", "about",
        "coarsely", "fashioned", "crisped", "nectar", "ounces", "kosher", "virgin", "cereal",
    }
)


def _json_ready(path: Path) -> bool:
    return path.is_file() and path.stat().st_size >= _MIN_JSON_BYTES


def _is_git_lfs_pointer(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size > 512:
        return False
    try:
        return _LFS_SIGNATURE in path.read_bytes()[:200]
    except OSError:
        return False


def _extract_full_format_json_from_zip(zip_path: Path, data_dir: Path) -> bool:
    """Достать ``full_format_recipes.json`` из zip (любая вложенность в архиве)."""
    try:
        with zipfile.ZipFile(zip_path) as zf:
            member: str | None = None
            for name in zf.namelist():
                if name.endswith(_EPICURIOUS_JSON):
                    member = name
                    break
            if not member:
                return False
            payload = zf.read(member)
    except (zipfile.BadZipFile, KeyError, OSError):
        return False
    if len(payload) < _MIN_JSON_BYTES:
        return False
    data_dir.mkdir(parents=True, exist_ok=True)
    dest = data_dir / _EPICURIOUS_JSON
    dest.write_bytes(payload)
    return _json_ready(dest)


def ensure_epicurious_data(
        zip_dir: Path | None = None,
        data_dir: Path | None = None,
) -> Path:
    """Получить ``full_format_recipes.json`` в ``data_dir`` из ``materials/Epicurious_dataset.zip``.

    Выполните ``git lfs pull``, если вместо zip в репозитории лежит LFS-pointer.
    """
    zdir = Path(zip_dir) if zip_dir else _MATERIALS
    ddir = Path(data_dir) if data_dir else _DATA
    ddir.mkdir(parents=True, exist_ok=True)
    jp = ddir / _EPICURIOUS_JSON

    if _json_ready(jp):
        return jp

    if jp.is_file():
        jp.unlink()

    zip_path = zdir / "Epicurious_dataset.zip"
    if zip_path.is_file() and not _is_git_lfs_pointer(zip_path):
        if _extract_full_format_json_from_zip(zip_path, ddir) and _json_ready(jp):
            return jp

    if zip_path.is_file() and _is_git_lfs_pointer(zip_path):
        raise FileNotFoundError(
            f"{zip_path} — это Git LFS pointer, не архив. Выполните в каталоге репозитория: git lfs pull"
        )

    if zip_path.is_file() and not _is_git_lfs_pointer(zip_path) and not _json_ready(jp):
        raise FileNotFoundError(
            f"В {zip_path} нет пригодного {_EPICURIOUS_JSON} после распаковки. Проверьте архив или git lfs pull."
        )

    raise FileNotFoundError(
        f"Нет файла {jp}. Положите полный Epicurious_dataset.zip в {zip_path} (после git lfs pull)."
    )


def ensure_epicurious_extracted(
        zip_dir: Path | None = None,
        data_dir: Path | None = None,
) -> None:
    """См. :func:`ensure_epicurious_data`."""
    ensure_epicurious_data(zip_dir=zip_dir, data_dir=data_dir)


def ingredient_blob(ingredients: Any) -> str:
    if not ingredients:
        return ""
    if isinstance(ingredients, list):
        parts = [str(x).lower() for x in ingredients]
    else:
        parts = [str(ingredients).lower()]
    blob = " ".join(parts)
    blob = re.sub(r"[^\w\s]", " ", blob)
    return re.sub(r"\s+", " ", blob).strip()


def rating_to_label(r: float) -> str:
    x = int(round(float(r)))
    x = max(0, min(5, x))
    if x <= 1:
        return "bad"
    if x <= 3:
        return "so-so"
    return "great"


def epicurious_search_url(title: str) -> str:
    from urllib.parse import quote

    q = quote(title.strip())
    return f"https://www.epicurious.com/search?content=recipe&q={q}"


def load_recipes_dataframe(json_path: Path) -> pd.DataFrame:
    with open(json_path, encoding="utf-8") as f:
        raw = json.load(f)
    rows = []
    for r in raw:
        title = r.get("title")
        rating = r.get("rating")
        if title is None or rating is None or (isinstance(rating, float) and np.isnan(rating)):
            continue
        t = str(title).strip()
        raw_url = r.get("url")
        if isinstance(raw_url, str) and raw_url.strip() and "epicurious.com" in raw_url:
            url = raw_url.strip()
        else:
            url = epicurious_search_url(t)
        cats = r.get("categories") or []
        meal_blob = (" ".join(str(c).lower() for c in cats) + " " + t.lower()).strip()
        rows.append(
            {
                "title": t,
                "rating": float(rating),
                "ingredients_text": ingredient_blob(r.get("ingredients", [])),
                "meal_blob": meal_blob,
                "url": url,
            }
        )
    df = pd.DataFrame(rows)
    df = df.drop_duplicates(subset=["title"], keep="first")
    df = df[df["ingredients_text"].str.len() > 0]
    df["label"] = df["rating"].map(rating_to_label)
    return df.reset_index(drop=True)


def _nutrients_to_pct_row(amounts_g_per_100g: dict[str, float]) -> dict[str, float]:
    out: dict[str, float] = {}
    for name, ref in _DV_G.items():
        amt = amounts_g_per_100g.get(name)
        if amt is None:
            continue
        if name == "Sodium" and amt > 200:  # likely already mg
            pct = (amt / ref) * 100.0
        elif name == "Sodium":
            pct = (amt * 1000.0 / ref) * 100.0  # g -> mg
        elif name in {"Vitamin D"}:
            pct = (amt / ref) * 100.0  # mcg
        elif name in {"Calcium", "Iron", "Potassium"}:
            if name == "Potassium" and amt < 10:  # probably already g; heuristics weak
                pct = (amt * 1000.0 / ref) * 100.0
            else:
                pct = (amt / ref) * 100.0
        else:
            pct = (amt / ref) * 100.0
        out[name] = round(float(np.clip(pct, 0, 500)), 2)
    return out


def fdc_fetch_per_100g(ingredient: str, api_key: str) -> dict[str, float] | None:
    url = "https://api.nal.usda.gov/fdc/v1/foods/search"
    params: dict[str, Any] = {"api_key": api_key, "query": ingredient, "pageSize": 1,
                              "dataType": ["Foundation", "SR Legacy"]}
    try:
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
    except requests.RequestException:
        return None
    data = r.json().get("foods") or []
    if not data:
        return None
    fdc_id = data[0].get("fdcId")
    if not fdc_id:
        return None
    time.sleep(0.08)
    detail = requests.get(f"https://api.nal.usda.gov/fdc/v1/food/{fdc_id}", params={"api_key": api_key}, timeout=20)
    detail.raise_for_status()
    js = detail.json()
    grams: dict[str, float] = {}
    for n in js.get("foodNutrients", []) or []:
        nid = (n.get("nutrient") or {}).get("id")
        if nid in _FDC_NUTRIENT_MAP:
            name = _FDC_NUTRIENT_MAP[nid]
            val = n.get("amount")
            if val is not None:
                grams[name] = float(val)
    if not grams:
        return None
    return grams


def build_nutrition_table(tokens: list[str], api_key: str | None) -> pd.DataFrame:
    rows = []
    for tok in sorted(set(tokens)):
        key = tok.lower().strip()
        grams: dict[str, float] | None = None
        if api_key:
            grams = fdc_fetch_per_100g(key, api_key)
        pct: dict[str, float]
        if grams:
            pct = _nutrients_to_pct_row(grams)
        else:
            fb = _NUTRIENT_FALLBACK_PCT.get(key) or _NUTRIENT_FALLBACK_PCT.get(key.rstrip("s"))
            if fb:
                pct = dict(fb)
            else:
                pct = {"Protein": 2, "Total Carbohydrate": 3, "Total Fat": 2, "Sodium": 2}
        row = {"ingredient": key}
        row.update(pct)
        rows.append(row)
    return pd.DataFrame(rows).fillna(0.0)


def tokenize_cli_like(blob: str) -> list[str]:
    blob = blob.lower()
    blob = re.sub(r"[^\w\s]", " ", blob)
    return [t for t in blob.split() if len(t) > 2]


def export_artifacts(
        json_path: Path | None = None,
        out_model: Path | None = None,
        out_recipes: Path | None = None,
        out_nutrition: Path | None = None,
        *,
        max_train_rows: int | None = None,
) -> None:
    """Train/export artifacts. ``max_train_rows`` subsamples the train split before GridSearch (faster notebook runs)."""
    ensure_epicurious_extracted()
    _DATA.mkdir(parents=True, exist_ok=True)
    json_path = json_path or _DATA / "full_format_recipes.json"
    out_model = out_model or _DATA / "rating_pipeline.joblib"
    out_recipes = out_recipes or _DATA / "recipes_with_urls.csv"
    out_nutrition = out_nutrition or _DATA / "nutrition_facts.csv"

    df = load_recipes_dataframe(Path(json_path))
    X_train, X_test, y_train, y_test = train_test_split(
        df["ingredients_text"],
        df["label"],
        test_size=0.2,
        random_state=42,
        stratify=df["label"],
    )
    if max_train_rows is not None and len(X_train) > max_train_rows:
        sub_idx = X_train.sample(max_train_rows, random_state=42).index
        X_train = X_train.loc[sub_idx]
        y_train = y_train.loc[sub_idx]

    pipe = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=3,
                    max_features=12000,
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=8000,
                    class_weight="balanced",
                    solver="lbfgs",
                ),
            ),
        ]
    )
    grid: dict[str, list[Any]] = {
        "clf__C": [0.25, 1.0, 4.0],
    }
    cv = GridSearchCV(pipe, grid, scoring="f1_macro", cv=3, n_jobs=-1, refit=True)
    cv.fit(X_train, y_train)
    pred = cv.predict(X_test)
    acc = accuracy_score(y_test, pred)
    print("Best CV params:", cv.best_params_, "accuracy (holdout):", round(acc, 4))

    best = cv.best_estimator_
    joblib.dump(best, out_model)

    df.to_csv(out_recipes, index=False)
    tfidf = best.named_steps["tfidf"]
    joblib.dump(tfidf.transform(df["ingredients_text"]), _DATA / "recipe_tfidf_matrix.joblib")

    vocab_tokens: list[str] = []
    for text in df["ingredients_text"]:
        vocab_tokens.extend(tokenize_cli_like(text))
    api_key = os.environ.get("FDC_API_KEY")
    nut = build_nutrition_table(vocab_tokens, api_key)
    nut.to_csv(out_nutrition, index=False)
    print("Wrote:", out_model, out_recipes, out_nutrition, "rows recipes:", len(df))


def naive_baselines(df: pd.DataFrame) -> dict[str, float]:
    """RMSE of mean rating regressor; accuracy of majority-label classifier (for notebook reporting)."""
    y_rating = df["rating"].values
    y_label = df["label"].values
    tr_idx, te_idx = train_test_split(np.arange(len(df)), test_size=0.2, random_state=42, stratify=y_label)
    mean_r = y_rating[tr_idx].mean()
    rmse = float(np.sqrt(mean_squared_error(y_rating[te_idx], np.full(len(te_idx), mean_r))))
    majority = pd.Series(y_label[tr_idx]).mode().iloc[0]
    acc = (y_label[te_idx] == majority).mean()
    return {"naive_rmse_rating": float(rmse), "naive_accuracy_majority": float(acc)}


# --- Nutritionist CLI logic ---------------------------------------------------


@dataclass
class SimilarRecipe:
    title: str
    rating: float
    url: str
    score: float


class Nutritionist:
    def __init__(
            self,
            src_dir: Path | None = None,
    ) -> None:
        self._src = Path(src_dir) if src_dir else Path(__file__).resolve().parent
        self._data = self._src / "data"
        self._pipe = joblib.load(self._data / "rating_pipeline.joblib")
        self._recipes = pd.read_csv(self._data / "recipes_with_urls.csv")
        self._nutrition = pd.read_csv(self._data / "nutrition_facts.csv")
        self._nut_cols = [c for c in self._nutrition.columns if c != "ingredient"]
        self._nut_map: dict[str, pd.Series] = {
            str(r["ingredient"]).strip().lower(): r for _, r in self._nutrition.iterrows()
        }
        self._tfidf = self._pipe.named_steps["tfidf"]
        mat_path = self._data / "recipe_tfidf_matrix.joblib"
        if mat_path.exists():
            self._corpus_x = joblib.load(mat_path)
        else:
            self._corpus_x = self._tfidf.transform(self._recipes["ingredients_text"])
        if "meal_blob" not in self._recipes.columns:
            self._recipes = self._recipes.copy()
            self._recipes["meal_blob"] = self._recipes["title"].astype(str).str.lower()

    def _user_blob(self, ingredients_arg: str) -> str:
        parts = [p.strip() for p in ingredients_arg.split(",") if p.strip()]
        return ingredient_blob(parts)

    def predict_label(self, ingredients_arg: str) -> str:
        blob = self._user_blob(ingredients_arg)
        if not blob:
            return "so-so"
        return str(self._pipe.predict([blob])[0])

    def forecast_blurb(self, label: str) -> str:
        if label == "bad":
            return (
                "You might find it tasty, but in our opinion, it is a bad idea to have a "
                "dish with that list of ingredients."
            )
        if label == "so-so":
            return (
                "This combination looks okay: not outstanding, but not hopeless either. "
                "Expect a middling crowd-pleaser rather than a show-stopper."
            )
        return (
            "Those ingredients often come together in highly rated recipes. "
            "We would be optimistic about how this dish could turn out."
        )

    def _nutrition_row_for_phrase(self, phrase: str) -> pd.Series | None:
        key = phrase.strip().lower()
        m = self._nutrition[self._nutrition["ingredient"] == key]
        if len(m):
            return m.iloc[0]
        for tok in re.split(r"\s+", key):
            if len(tok) < 3:
                continue
            m = self._nutrition[self._nutrition["ingredient"] == tok]
            if len(m):
                return m.iloc[0]
        return None

    def _nutrition_row_for_token(self, tok: str) -> pd.Series | None:
        key = tok.strip().lower()
        if len(key) < 3:
            return None
        row = self._nut_map.get(key)
        return row if row is not None else None

    def _nutrients_for_ingredients_text(self, text: str) -> dict[str, float]:
        acc: dict[str, float] = dict.fromkeys(self._nut_cols, 0.0)
        for tok in tokenize_cli_like(text):
            row = self._nutrition_row_for_token(tok)
            if row is None:
                continue
            for c in self._nut_cols:
                try:
                    acc[c] += float(row.get(c, 0) or 0)
                except (TypeError, ValueError):
                    continue
        return acc

    def _meal_indices(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        mb = self._recipes["meal_blob"].fillna("").astype(str).str.lower()
        b_mask = mb.str.contains(
            r"breakfast|brunch|pancake|waffle|oatmeal|french toast|cereal|granola|omelet|omelette",
            regex=True,
            na=False,
        )
        l_mask = mb.str.contains(
            r"lunch|sandwich|wrap|burger|taco|salad|slaw|picnic",
            regex=True,
            na=False,
        ) & ~b_mask
        d_mask = mb.str.contains(
            r"dinner|supper|roast|casserole|stew|curry|gratin|brais|braise|ragu|"
            r"pot roast|main course|entree|hearty",
            regex=True,
            na=False,
        )
        d_mask = d_mask | (~b_mask & ~l_mask)
        b_idx = np.flatnonzero(b_mask.to_numpy())
        l_idx = np.flatnonzero(l_mask.to_numpy())
        d_idx = np.flatnonzero(d_mask.to_numpy())
        n = len(self._recipes)
        all_idx = np.arange(n)
        if b_idx.size == 0:
            b_idx = all_idx
        if l_idx.size == 0:
            l_idx = all_idx
        if d_idx.size == 0:
            d_idx = all_idx
        return b_idx, l_idx, d_idx

    @staticmethod
    def _menu_nutrients_ok(totals: dict[str, float]) -> bool:
        for _k, v in totals.items():
            if v > 100.5:
                return False
        protein = totals.get("Protein", 0.0)
        carb = totals.get("Total Carbohydrate", 0.0)
        fat = totals.get("Total Fat", 0.0)
        # «Основная часть» суточных макросов — без требования закрыть всё 100%
        if protein + carb + fat < 35.0:
            return False
        if protein < 8.0 or carb < 8.0:
            return False
        return True

    def daily_menu_report(self, seed: int | None = None, max_trials: int = 8000) -> str:
        """Бонус README: случайный завтрак, обед и ужин с нутриентами ≤ 100% DV и макс. суммой рейтингов."""
        rng = np.random.default_rng(seed)
        b_idx, l_idx, d_idx = self._meal_indices()
        labels = ("BREAKFAST", "LUNCH", "DINNER")
        col_ix = {c: i for i, c in enumerate(self._nut_cols)}
        n_rec = len(self._recipes)
        nut_m = np.zeros((n_rec, len(self._nut_cols)), dtype=np.float64)
        ratings = self._recipes["rating"].astype(float).to_numpy()
        # Один рецепт ≈ порция: ограничиваем вклад по нутриенту (сумма токенов иначе раздувает % DV)
        meal_cap = 42.0
        for i in range(n_rec):
            vec = self._nutrients_for_ingredients_text(str(self._recipes.iloc[i]["ingredients_text"]))
            for c, j in col_ix.items():
                nut_m[i, j] = min(float(vec.get(c, 0.0)), meal_cap)
        best_triple: tuple[int, int, int] | None = None
        best_rating = -1.0
        for _ in range(max_trials):
            ib = int(rng.choice(b_idx))
            il = int(rng.choice(l_idx))
            id_ = int(rng.choice(d_idx))
            if len({ib, il, id_}) < 3:
                continue
            combined = nut_m[ib] + nut_m[il] + nut_m[id_]
            tot = {self._nut_cols[j]: float(combined[j]) for j in range(len(self._nut_cols))}
            if not self._menu_nutrients_ok(tot):
                continue
            rsum = float(ratings[ib] + ratings[il] + ratings[id_])
            if rsum > best_rating:
                best_rating = rsum
                best_triple = (ib, il, id_)
        if best_triple is None:
            return (
                "Could not sample a valid menu (nutrient caps / coverage). "
                "Run `python src/recipes.py --train` with FDC_API_KEY for a richer table, or retry.\n"
            )
        blocks: list[str] = []
        for label, idx in zip(labels, best_triple, strict=True):
            row = self._recipes.iloc[idx]
            ing = str(row["ingredients_text"])
            toks = sorted(
                {t for t in tokenize_cli_like(ing) if t not in _MENU_TOKEN_SKIP and len(t) > 2}
            )
            lines = [label, "-" * 21, f"{row['title']} (rating: {float(row['rating']):g})", "Ingredients:"]
            for t in toks[:50]:
                lines.append(f"- {t}")
            if len(toks) > 50:
                lines.append("- …")
            lines.append("Nutrients:")
            for j, c in enumerate(self._nut_cols):
                v = float(nut_m[idx, j])
                if v <= 0:
                    continue
                lines.append(f"- {c.lower().replace(' ', '_')}: {v:.0f}%")
            lines.append(f"URL: {row['url']}")
            blocks.append("\n".join(lines))
        return "\n\n".join(blocks) + "\n"

    def nutrition_section(self, ingredients_arg: str) -> str:
        parts = [p.strip() for p in ingredients_arg.split(",") if p.strip()]
        lines: list[str] = []
        for raw in parts:
            title = raw[:1].upper() + raw[1:] if raw else raw
            lines.append(title)
            row = self._nutrition_row_for_phrase(raw)
            if row is None:
                lines.append("No reliable nutrition match in our table for this item.")
                continue
            for col in self._nut_cols:
                val = row.get(col, 0.0)
                try:
                    v = float(val)
                except (TypeError, ValueError):
                    continue
                if v <= 0:
                    continue
                pretty = str(col).replace("_", " ")
                lines.append(f"{pretty} - {v:.0f}% of Daily Value")
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    def top_similar(self, ingredients_arg: str, k: int = 3) -> list[SimilarRecipe]:
        blob = self._user_blob(ingredients_arg)
        if not blob:
            return []
        q = self._tfidf.transform([blob])
        sims = cosine_similarity(q, self._corpus_x).ravel()
        idx = np.argsort(-sims)[:k]
        out: list[SimilarRecipe] = []
        for i in idx:
            r = self._recipes.iloc[int(i)]
            out.append(
                SimilarRecipe(
                    title=str(r["title"]),
                    rating=float(r["rating"]),
                    url=str(r["url"]),
                    score=float(sims[int(i)]),
                )
            )
        return out

    def similar_section(self, ingredients_arg: str) -> str:
        items = self.top_similar(ingredients_arg, 3)
        lines: list[str] = []
        for s in items:
            u = s.url
            lines.append(f"- {s.title}, rating: {s.rating:g}, URL:")
            start = 0
            width = 72
            while start < len(u):
                end = min(start + width, len(u))
                if end < len(u):
                    # Do not split on "%" — it breaks percent-encoding (e.g. %20).
                    cut = u.rfind("/", start + 40, end)
                    if cut == -1 or cut <= start:
                        cut = u.rfind("&", start + 40, end)
                    if cut == -1 or cut <= start:
                        cut = u.rfind("?", start + 40, end)
                    if cut == -1 or cut <= start:
                        cut = u.rfind("-", start + 40, end)
                    if cut == -1 or cut <= start:
                        cut = end - 1
                    end = min(cut + 1, len(u))
                lines.append(u[start:end])
                start = end
        return "\n".join(lines) + "\n"

    def full_report(self, ingredients_arg: str) -> str:
        label = self.predict_label(ingredients_arg)
        parts = [
            "I. OUR FORECAST",
            self.forecast_blurb(label),
            "II. NUTRITION FACTS",
            self.nutrition_section(ingredients_arg).rstrip("\n"),
            "III. TOP-3 SIMILAR RECIPES:",
            self.similar_section(ingredients_arg).rstrip("\n"),
        ]
        return "\n".join(parts) + "\n"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "--train":
            export_artifacts()
        elif cmd == "--extract":
            jp = ensure_epicurious_data()
            print("OK:", jp, f"({jp.stat().st_size} bytes)")
        else:
            sys.stderr.write("Usage: python src/recipes.py [--train | --extract]\n")
            sys.exit(2)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            n = Nutritionist()
            print(n.full_report("milk, honey, jam"))
