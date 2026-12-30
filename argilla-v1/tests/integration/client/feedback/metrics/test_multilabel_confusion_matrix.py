# Copyright 2023-present The Argilla Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Regression test for MultiLabelConfusionMatrixMetric.

Bug: responses/suggestions reach _compute already binarized, but the old
code passed labels=[0, 1] to sklearn's multilabel_confusion_matrix. For
indicator-matrix input, `labels` selects column indices, so only the first
two classes were reported and the rest were silently dropped. The
DataFrame index/columns were also labelled true/false while sklearn
returns [[TN, FP], [FN, TP]] (false before true).
"""

import pytest

pytest.importorskip("sklearn")
pytest.importorskip("pandas")

from argilla_v1.client.feedback.metrics.annotator_metrics import (
    MultiLabelConfusionMatrixMetric,
)


def test_multilabel_confusion_matrix_reports_every_class():
    responses = [("a", "b"), ("a",), ("c",), ("b", "c")]
    suggestions = [("a",), ("a", "c"), ("c",), ("b",)]

    metric = MultiLabelConfusionMatrixMetric.__new__(
        MultiLabelConfusionMatrixMetric
    )
    binarized_responses, binarized_suggestions = metric._pre_process(
        responses, suggestions
    )
    report = metric._compute(binarized_responses, binarized_suggestions)

    # All three classes are reported, not just the first two.
    assert set(report) == {"a", "b", "c"}

    # Class c: TN=1, FP=1, FN=1, TP=1.
    assert report["c"].values.tolist() == [[1, 1], [1, 1]]

    # sklearn order is false before true on both axes.
    assert list(report["c"].index) == ["responses_c_false", "responses_c_true"]
    assert list(report["c"].columns) == [
        "suggestions_c_false",
        "suggestions_c_true",
    ]

    # Spot-check the other classes too.
    assert report["a"].values.tolist() == [[2, 0], [0, 2]]
    assert report["b"].values.tolist() == [[2, 0], [1, 1]]
