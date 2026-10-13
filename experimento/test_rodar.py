"""Regressões da retomada e do registro de falhas, sem inferência real."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch

import numpy as np


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.exp = self.root / "experimento"
        for folder in (self.exp / "prompts", self.exp / "execucoes",
                       self.root / "dados", self.root / "piloto/dados"):
            folder.mkdir(parents=True)
        shutil.copy(Path(__file__).with_name("rodar.py"), self.exp / "rodar.py")
        (self.exp / "prompts/v1.txt").write_text("{claim}\n{evidencias}")
        items = [dict(id=str(i), particao="calibracao", data_item="2026-01-01",
                      url_checagem=f"item-{i}", alegacao=f"alegacao {i}",
                      autor_alegacao="", rotulo="falso", composta=False,
                      agencia="agencia") for i in range(4)]
        base = [dict(url_checagem=f"base-{i}", data_item="2025-01-01",
                     alegacao=f"base {i}", texto="texto", agencia="agencia",
                     rotulo_original="falso", titulo_checagem="titulo")
                for i in range(10)]
        for path, rows in ((self.root / "dados/itens.jsonl", items),
                           (self.root / "piloto/dados/base.jsonl", base)):
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        cache = self.root / "piloto/dados/emb_base.npy"
        np.save(cache, np.array([[1., i + 1.] for i in range(10)]))
        Path(str(cache) + ".urls.json").write_text(json.dumps([b["url_checagem"] for b in base]))
        self.output = self.exp / "execucoes/test.jsonl"

    def run_experiment(self, failures=()):
        calls = 0

        def response(request, **kwargs):
            nonlocal calls
            if request.full_url.endswith("/embed"):
                return io.BytesIO(json.dumps({"embeddings": [[1., 1.]]}).encode())
            calls += 1
            if calls in failures:
                raise TimeoutError("falha simulada")
            return io.BytesIO(json.dumps({"response": '{"veredito":"falso"}',
                                         "prompt_eval_count": 5, "eval_count": 5}).encode())

        args = [str(self.exp / "rodar.py"), "--modelo", "ollama:fake", "--id", "test"]
        with patch("sys.argv", args), patch("urllib.request.urlopen", side_effect=response), \
                patch("subprocess.run") as process, contextlib.redirect_stdout(io.StringIO()):
            process.return_value.stdout = "test"
            runpy.run_path(args[0], run_name="__main__")
        return [json.loads(line) for line in self.output.read_text().splitlines()]

    def test_resume_preserves_control_evidence_and_completed_records(self):
        full = self.run_experiment()
        for count in (3, 5):
            with self.subTest(completed_records=count):
                prefix = "".join(json.dumps(r) + "\n" for r in full[:count])
                self.output.write_text(prefix)
                resumed = self.run_experiment()
                self.assertTrue(self.output.read_text().startswith(prefix))
                self.assertEqual(len(resumed), len(full))
                for original, resumed_row in zip(full, resumed):
                    for key in ("id", "condicao", "evidencias", "veredito"):
                        self.assertEqual(original[key], resumed_row[key])

    def test_failure_records_unknown_cost_and_continues(self):
        rows = self.run_experiment(failures=(1, 5))
        self.assertEqual(len(rows), 12)
        for index in (0, 4):
            self.assertEqual(rows[index]["veredito"], "INVALIDO")
            self.assertIsNone(rows[index]["custo_usd"])
        self.assertEqual(rows[5]["veredito"], "falso")


if __name__ == "__main__":
    unittest.main()
