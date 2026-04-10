from __future__ import annotations

import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from .corpus import KnowledgeDocument, build_default_corpus


TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


@dataclass(frozen=True)
class RankedDocument:
    document: KnowledgeDocument
    score: float


class SmallCyberLanguageModel:
    def __init__(
        self,
        documents: list[KnowledgeDocument] | None = None,
        random_seed: int = 7,
    ) -> None:
        self.documents = documents or build_default_corpus()
        self.random = random.Random(random_seed)
        self.unigrams: Counter[str] = Counter()
        self.bigrams: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.doc_tokens: dict[str, Counter[str]] = {}
        self._train()

    def _train(self) -> None:
        for document in self.documents:
            tokens = tokenize(document.title + " " + document.body)
            self.doc_tokens[document.doc_id] = Counter(tokens)
            self.unigrams.update(tokens)
            padded = ["<s>", *tokens, "</s>"]
            for left, right in zip(padded, padded[1:]):
                self.bigrams[(left,)] [right] += 1

    def retrieve(self, question: str, limit: int = 3) -> list[RankedDocument]:
        query = tokenize(question)
        if not query:
            return [RankedDocument(document=doc, score=0.0) for doc in self.documents[:limit]]

        ranked: list[RankedDocument] = []
        query_counts = Counter(query)
        for document in self.documents:
            doc_counts = self.doc_tokens[document.doc_id]
            overlap = sum(min(doc_counts[token], count) for token, count in query_counts.items())
            tag_bonus = sum(1 for token in query if token in document.tags) * 1.5
            score = overlap + tag_bonus + (0.25 if document.source == "combined" else 0.0)
            ranked.append(RankedDocument(document=document, score=score))
        ranked.sort(key=lambda item: (-item.score, item.document.title))
        return ranked[:limit]

    def complete(self, prompt: str, max_tokens: int = 24) -> str:
        prompt_tokens = tokenize(prompt)
        current = prompt_tokens[-1] if prompt_tokens else "<s>"
        generated: list[str] = []
        for _ in range(max_tokens):
            candidates = self.bigrams.get((current,)) or self.bigrams.get(("<s>",))
            if not candidates:
                break
            token = self._sample(candidates)
            if token == "</s>":
                break
            generated.append(token)
            current = token
        suffix = " ".join(generated).strip()
        return f"{prompt.strip()} {suffix}".strip()

    def answer(self, question: str) -> dict[str, object]:
        ranked = self.retrieve(question, limit=3)
        top = ranked[0].document
        intent = self._classify_intent(question)
        answer = self._compose_answer(question=question, intent=intent, ranked=ranked)
        return {
            "intent": intent,
            "answer": answer,
            "top_source": top.source,
            "citations": [item.document.doc_id for item in ranked],
        }

    def _compose_answer(
        self,
        question: str,
        intent: str,
        ranked: list[RankedDocument],
    ) -> str:
        snippets = [item.document.body for item in ranked[:2] if item.score > 0]
        if not snippets:
            snippets = [doc.body for doc in build_default_corpus()[:2]]

        if intent == "crq":
            prefix = (
                "This is primarily a CRQ question. Use FAIR scenario inputs such as threat event frequency, "
                "vulnerability, and loss magnitude, then quantify residual annual loss with the CRQ engine."
            )
        elif intent == "crvm":
            prefix = (
                "This is primarily a CRVM question. Start from asset, exposure, and remediation workflow data, "
                "then use those operational signals to prioritize action."
            )
        else:
            prefix = (
                "This spans both CRVM and CRQ. Start with CRVM evidence on risky assets and weak controls, "
                "then map that evidence into a FAIR scenario for quantified business impact in CRQ."
            )
        evidence = " ".join(snippets)
        return f"{prefix} {evidence}"

    def _classify_intent(self, question: str) -> str:
        tokens = set(tokenize(question))
        crq_terms = {"fair", "ale", "loss", "quantify", "quantification", "scenario", "monte", "ransomware"}
        crvm_terms = {"asset", "assets", "vulnerability", "exposure", "patch", "workflow", "inventory", "posture"}
        crq_hits = len(tokens & crq_terms)
        crvm_hits = len(tokens & crvm_terms)
        if crq_hits and not crvm_hits:
            return "crq"
        if crvm_hits and not crq_hits:
            return "crvm"
        return "combined"

    def _sample(self, candidates: Counter[str]) -> str:
        total = sum(candidates.values())
        pick = self.random.randint(1, total)
        running = 0
        for token, weight in candidates.items():
            running += weight
            if running >= pick:
                return token
        return next(iter(candidates))
