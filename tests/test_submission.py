"""Unlabelled test export must be stable and never use hidden outcome labels."""
import pandas as pd
import pytest
from backend.main import MODEL
from ml.predict import predict_csv


@pytest.mark.skipif(not MODEL.exists(), reason="Train a model first")
def test_submission_export_never_reads_target(tmp_path):
    sample = pd.read_csv("data/generated/test.csv").head(4).copy()
    first_input = tmp_path / "input1.csv"
    second_input = tmp_path / "input2.csv"
    output1, output2 = tmp_path / "pred1.csv", tmp_path / "pred2.csv"
    sample.to_csv(first_input, index=False)
    altered = sample.copy()
    altered["actual_delivery_time_min"] = 999999  # unavailable in hidden test
    altered.to_csv(second_input, index=False)
    result1 = predict_csv(first_input, output1, batch_size=2)
    result2 = predict_csv(second_input, output2, batch_size=2)
    assert result1["rows"] == 4
    assert result2["labels_used"] is False
    assert output1.read_bytes() == output2.read_bytes()
    csv = pd.read_csv(output1)
    assert csv.columns.tolist() == ["order_id", "predicted_delivery_time_min"]
    assert csv.order_id.tolist() == sample.order_id.tolist()
    assert (csv.predicted_delivery_time_min > 0).all()


@pytest.mark.skipif(not MODEL.exists(), reason="Train a model first")
def test_unlabelled_hidden_input_is_supported(tmp_path):
    sample = pd.read_csv("data/generated/test.csv").head(2).copy()
    sample = sample.drop(columns=["actual_delivery_time_min"])
    path = tmp_path / "unlabelled.csv"
    sample.to_csv(path, index=False)
    output = tmp_path / "submission.csv"
    assert predict_csv(path, output)["rows"] == 2


def test_missing_unseen_csv_has_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        predict_csv(tmp_path / "missing.csv", tmp_path / "out.csv")
