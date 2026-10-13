"""Regressões da retomada e do registro de falhas, sem inferência real."""
import contextlib
import hashlib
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

    LONG_ANALYSIS = "x" * 2000

    def run_experiment(self, failures=(), extra_args=(), digest="digest-fake"):
        calls = 0

        def response(request, **kwargs):
            nonlocal calls
            if request.full_url.endswith("/tags"):
                return io.BytesIO(json.dumps({"models": [
                    {"name": "fake", "digest": digest},
                    {"name": "embeddinggemma:latest", "digest": "digest-emb"}]}).encode())
            if request.full_url.endswith("/embed"):
                return io.BytesIO(json.dumps({"embeddings": [[1., 1.]]}).encode())
            calls += 1
            if calls in failures:
                raise TimeoutError("falha simulada")
            body = json.dumps({"analise": self.LONG_ANALYSIS, "veredito": "falso"})
            return io.BytesIO(json.dumps({"response": body,
                                         "prompt_eval_count": 5, "eval_count": 5}).encode())

        args = [str(self.exp / "rodar.py"), "--modelo", "ollama:fake", "--id", "test", *extra_args]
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

    def test_record_keeps_full_prompt_and_untruncated_response(self):
        rows = self.run_experiment()
        first = rows[0]
        self.assertEqual(first["prompt"], "alegacao 0\n" + first["bloco_evidencias"])
        self.assertIn("[Checagem 1]", first["bloco_evidencias"])
        self.assertEqual(json.loads(first["resposta"])["analise"], self.LONG_ANALYSIS)
        sem_rag = next(r for r in rows if r["condicao"] == "sem_rag")
        self.assertEqual(sem_rag["bloco_evidencias"], "(nenhuma evidência fornecida)")

    def test_meta_records_digests_prompt_hash_and_runner_hash(self):
        self.run_experiment()
        meta = json.loads((self.exp / "execucoes/test.meta.json").read_text())
        self.assertEqual(meta["digest_modelo"], "digest-fake")
        self.assertEqual(meta["digest_embedding"], "digest-emb")
        prompt_text = (self.exp / "prompts/v1.txt").read_text()
        self.assertEqual(meta["prompt_sha256"], hashlib.sha256(prompt_text.encode()).hexdigest())
        runner = (self.exp / "rodar.py").read_bytes()
        self.assertEqual(meta["runner_sha256"], hashlib.sha256(runner).hexdigest())

    def test_resume_with_changed_parameters_aborts_without_writing(self):
        full = self.run_experiment()
        before = self.output.read_text()
        for extra in (("--k", "2"), ("--maxch", "10"), ("--prompt", "v2")):
            with self.subTest(extra=extra):
                (self.exp / "prompts/v2.txt").write_text("outro {claim}\n{evidencias}")
                with self.assertRaises(SystemExit):
                    self.run_experiment(extra_args=extra)
                self.assertEqual(self.output.read_text(), before)
        with self.subTest(extra="digest"), self.assertRaises(SystemExit):
            self.run_experiment(digest="outro-digest")
        self.assertEqual(self.output.read_text(), before)
        self.assertEqual(len(full), 12)

    def test_resume_with_changed_prompt_text_aborts(self):
        self.run_experiment()
        (self.exp / "prompts/v1.txt").write_text("{claim} mudou\n{evidencias}")
        with self.assertRaises(SystemExit):
            self.run_experiment()

    def test_resume_with_legacy_meta_without_new_fields_continues(self):
        full = self.run_experiment()
        meta_path = self.exp / "execucoes/test.meta.json"
        meta = json.loads(meta_path.read_text())
        for key in ("digest_modelo", "digest_embedding", "prompt_sha256", "runner_sha256"):
            meta.pop(key)
        meta_path.write_text(json.dumps(meta))
        self.output.write_text("".join(json.dumps(r) + "\n" for r in full[:4]))
        resumed = self.run_experiment()
        self.assertEqual(len(resumed), len(full))


if __name__ == "__main__":
    unittest.main()
