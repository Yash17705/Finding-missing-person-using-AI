import os
import json
import pickle
import traceback

import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import KNeighborsClassifier

from pages.helper import db_queries


def _get_db_row_count(submitted_by: str, is_admin: bool = False) -> int:
    """Return the number of NF registered cases for this user (used for cache invalidation)."""
    try:
        rows = db_queries.get_training_data(submitted_by, is_admin=is_admin)
        return len(list(rows))
    except Exception:
        return -1


def get_train_data(submitted_by: str, is_admin: bool = False):
    """
    Gets the training data for the user logged in.

    Args:
        submitted_by: str
        is_admin: bool
    """
    try:
        result = db_queries.get_training_data(submitted_by, is_admin=is_admin)

        d1 = pd.DataFrame(result, columns=["label", "face_mesh"])
        d1["face_mesh"] = d1["face_mesh"].apply(lambda x: json.loads(x))

        d2 = pd.DataFrame(d1.pop("face_mesh").values.tolist(), index=d1.index).rename(
            columns=lambda x: "fm_{}".format(x + 1)
        )
        df = d1.join(d2)
        return df["label"], df.drop("label", axis=1)

    except Exception as e:
        traceback.print_exc()
        raise e


def train(submitted_by: str, is_admin: bool = False):
    """
    Trains a KNN Model on the submitted cases.
    Skips retraining if the DB row count hasn't changed since the last run.

    Args:
        submitted_by: str
        is_admin: bool

    Returns:
        dict - {
            "status": bool - whether the functional call was successful or not
            "message": str - message returned on each case
        }
    """
    model_name = "classifier.pkl"
    cache_file = "classifier_cache.txt"

    current_count = _get_db_row_count(submitted_by, is_admin=is_admin)

    # Check cache: if row count matches and model file exists, skip retraining
    if os.path.isfile(model_name) and os.path.isfile(cache_file):
        try:
            with open(cache_file, "r") as f:
                cached = f.read().strip().split(":")
                cached_user = cached[0]
                cached_count = int(cached[1])
            expected_user = "admin" if is_admin else submitted_by
            if cached_user == expected_user and cached_count == current_count:
                return {"status": True, "message": "Model up to date (cache hit)"}
        except Exception:
            pass  # Cache read failed — retrain

    # Remove stale model
    if os.path.isfile(model_name):
        os.remove(model_name)

    try:
        labels, key_pts = get_train_data(submitted_by, is_admin=is_admin)
        if len(labels) == 0:
            return {"status": False, "message": "No cases available to train"}
        le = LabelEncoder()
        encoded_labels = le.fit_transform(labels)
        classifier = KNeighborsClassifier(
            n_neighbors=len(labels), algorithm="ball_tree", weights="distance"
        )
        classifier.fit(key_pts, encoded_labels)

        with open(model_name, "wb") as file:
            pickle.dump((le, classifier), file)

        # Save cache metadata
        cache_id = "admin" if is_admin else submitted_by
        with open(cache_file, "w") as f:
            f.write(f"{cache_id}:{current_count}")

        return {"status": True, "message": "Model Refreshed"}
    except Exception as e:
        traceback.print_exc()
        return {"status": False, "message": str(e)}


if __name__ == "__main__":
    result = train("admin")
