from collections.abc import Callable
from types import ModuleType

import pytest
from sqlalchemy import Engine, text


def test_releases_payments_of_deleted_contracts_but_keeps_exclusions(
    monkeypatch: pytest.MonkeyPatch,
    load_migration: Callable[[int], ModuleType],
    migration_test_engine: Engine,
):
    migration = load_migration(81)
    with migration_test_engine.begin() as conn:
        conn.execute(
            text("CREATE TABLE transactions (id INTEGER PRIMARY KEY, contract_id INTEGER, contract_assignment TEXT)")
        )
        conn.execute(
            text(
                "INSERT INTO transactions (id, contract_id, contract_assignment) VALUES "
                "(1, NULL, 'MANUAL'), "  # contract deleted -> released
                "(2, NULL, 'AUTO'), "  # contract deleted -> released
                "(3, NULL, 'EXCLUDED'), "  # removed by the user -> untouched
                "(4, 7, 'MANUAL'), "  # still assigned -> untouched
                "(5, NULL, NULL)"  # never assigned -> untouched
            )
        )
        monkeypatch.setattr(target=migration.op, name="get_bind", value=lambda: conn)

        migration.upgrade()

        rows = {
            row[0]: (row[1], row[2])
            for row in conn.execute(text("SELECT id, contract_id, contract_assignment FROM transactions"))
        }
    assert rows == {
        1: (None, None),
        2: (None, None),
        3: (None, "EXCLUDED"),
        4: (7, "MANUAL"),
        5: (None, None),
    }
