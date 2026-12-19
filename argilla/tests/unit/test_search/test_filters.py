# Copyright 2024-present, Argilla, Inc.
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

import pytest

from argilla.records import Filter


class TestFilters:
    def test_filter_by_responses_status(self):
        test_filter = Filter(("response.status", "in", ["submitted", "discard"]))
        assert test_filter.api_model().model_dump(by_alias=True) == {
            "type": "and",
            "and": [
                {
                    "scope": {"entity": "response", "property": "status", "question": None},
                    "type": "terms",
                    "values": ["submitted", "discard"],
                }
            ],
        }

    def test_filter_with_none_conditions(self):
        test_filter = Filter(None)
        assert test_filter.conditions == []
        assert test_filter.api_model().model_dump(by_alias=True) == {
            "type": "and",
            "and": [],
        }

    @pytest.mark.parametrize(
        "question_name",
        [
            "metadata_quality",
            "edit_suggestion",
            "quality_score",
            "support_agent",
            "entity_type",
            "model_response",
        ],
    )
    def test_filter_question_names_matching_scope_keywords_without_dot(self, question_name):
        test_filter = Filter((question_name, "==", "good"))
        assert test_filter.api_model().model_dump(by_alias=True) == {
            "type": "and",
            "and": [
                {
                    "scope": {"entity": "suggestion", "property": "value", "question": question_name},
                    "type": "terms",
                    "values": ["good"],
                }
            ],
        }

    @pytest.mark.parametrize(
        ("field", "expected_scope"),
        [
            ("metadata.source", {"entity": "metadata", "metadata_property": "source"}),
            ("label.suggestion", {"entity": "suggestion", "property": "value", "question": "label"}),
            ("label.score", {"entity": "suggestion", "property": "score", "question": "label"}),
            ("label.agent", {"entity": "suggestion", "property": "agent", "question": "label"}),
            ("label.type", {"entity": "suggestion", "property": "type", "question": "label"}),
            ("label.response", {"entity": "response", "property": None, "question": "label"}),
        ],
    )
    def test_filter_dotted_scopes(self, field, expected_scope):
        test_filter = Filter((field, "==", "val"))
        assert test_filter.api_model().model_dump(by_alias=True) == {
            "type": "and",
            "and": [
                {
                    "scope": expected_scope,
                    "type": "terms",
                    "values": ["val"],
                }
            ],
        }
