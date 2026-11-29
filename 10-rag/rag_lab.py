#!/usr/bin/env python3
"""Compare retrievers and evidence packing on a small fictional Korean corpus."""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import zip_longest
from math import log, log2
import re
from typing import Optional
import unicodedata


@dataclass(frozen=True)
class Chunk:
    id: str
    title: str
    span: str
    text: str
    audience: str = "public"
    start: str = "2026-01-01"
    end: Optional[str] = None

    def citation(self):
        return f"[{self.id} · {self.title} {self.span}] {self.text}"


@dataclass(frozen=True)
class Query:
    id: str
    text: str
    evidence: frozenset
    as_of: str = "2026-11-29"
    audience: str = "public"


CHUNKS = (
    Chunk("refund-old", "환불 규정 v1", "§2", "워크숍은 결제 후 3일 이내에 환불을 신청할 수 있습니다.",
          end="2026-08-01"),
    Chunk("refund", "환불 규정 v2", "§2", "워크숍은 결제 후 7일 이내에 환불을 신청할 수 있습니다.",
          start="2026-08-01"),
    Chunk("refund-route", "환불 규정 v2", "§3", "신청 절차는 고객 포털의 결제 내역에서 환불 요청 양식을 제출하는 것입니다.",
          start="2026-08-01"),
    Chunk("receipt", "결제 안내", "§4", "고객 포털의 결제 내역에서 세금계산서 대신 거래 명세서를 내려받을 수 있습니다."),
    Chunk("lock", "계정 이용 안내", "§1", "로그인 암호를 다섯 번 틀리면 계정이 잠깁니다. 별도 조치 없이 30분 뒤 잠금이 풀립니다."),
    Chunk("reset", "계정 이용 안내", "§2", "비밀번호를 잊은 경우 로그인 화면의 암호 재설정에서 등록 이메일을 인증합니다."),
    Chunk("device", "기기 설정 매뉴얼", "§3", "코드 AX-17은 무선 센서의 배터리가 부족할 때 표시됩니다."),
    Chunk("gateway", "기기 설정 매뉴얼", "§4", "코드 AX-71은 게이트웨이가 사내 네트워크에 연결되지 않았다는 뜻입니다."),
    Chunk("stop", "시설 출입 안내", "§1", "휠체어 이용자는 지하 1층 동문에서 엘리베이터로 이동할 수 있습니다."),
    Chunk("parking", "시설 출입 안내", "§2", "방문객 차량은 서문 옥외 주차장을 사용합니다. 이용 시간은 오전 8시부터 오후 8시입니다."),
    Chunk("hold", "자료 이용 안내", "§2", "반납 기한까지 연장이 필요하면 자료 열람실에서 한 차례, 14일 동안 대출을 연장할 수 있습니다."),
    Chunk("lunch", "워크숍 참가 안내", "§5", "점심 식사는 등록비에 포함됩니다. 식단 변경 신청은 행사 사흘 전까지 받습니다."),
    Chunk("badge", "워크숍 참가 안내", "§6", "다른 사람에게 참가 등록을 양도하려면 행사 전날까지 운영 창구에 두 사람의 이름을 알려 주세요."),
    Chunk("internal", "운영 대응 기록", "§7", "로그인 계정 잠금이 풀리지 않는 경우 운영 담당자는 검토 대기열에 기록합니다.",
          audience="staff"),
    Chunk("renewal", "멤버십 이용 안내", "§3", "멤버십은 고객 포털에서 자동 결제를 끌 수 있습니다. 남은 기간 동안 혜택이 유지됩니다."),
    Chunk("cancel-event", "워크숍 참가 안내", "§7", "주최 측 사정으로 워크숍이 취소되면 운영 창구에서 참가자에게 별도로 안내합니다."),
)

QUERIES = (
    Query("Q01", "워크숍 결제 후 환불 신청은 며칠 이내에 할 수 있나요?", frozenset({"refund"})),
    Query("Q02", "2026년 7월 워크숍 결제 후 환불은 며칠 이내에 신청했나요?",
          frozenset({"refund-old"}), as_of="2026-07-15"),
    Query("Q03", "워크숍 값을 돌려받을 수 있는 기한과 접수하는 곳을 알려줘.", frozenset({"refund", "refund-route"})),
    Query("Q04", "AX-17 표시가 무슨 뜻이죠?", frozenset({"device"})),
    Query("Q05", "여러 번 비번을 잘못 쳐서 접속이 막혔는데 언제 다시 들어갈 수 있나요?", frozenset({"lock"})),
    Query("Q06", "비밀번호를 잊었는데 어떻게 바꿔요?", frozenset({"reset"})),
    Query("Q07", "휠체어를 타고 들어갈 수 있는 입구는 어디예요?", frozenset({"stop"})),
    Query("Q08", "방문객 주차장 이용 시간과 위치가 궁금해요.", frozenset({"parking"})),
    Query("Q09", "빌린 자료를 좀 더 오래 갖고 있어도 되나요?", frozenset({"hold"})),
    Query("Q10", "수업 이름표를 친구 이름으로 넘기는 방법이 있나요?", frozenset({"badge"})),
    Query("Q11", "다음 달 멤버십 요금이 또 청구되지 않게 하려면?", frozenset({"renewal"})),
    Query("Q12", "워크숍 등록비에 점심 식사가 포함되나요?", frozenset({"lunch"})),
    Query("Q13", "검토 대기열에 기록하는 운영 대응 절차를 알려줘.", frozenset({"internal"}), audience="staff"),
    Query("Q14", "검토 대기열에 기록하는 운영 대응 절차를 알려줘.", frozenset()),
    Query("Q15", "AX-17 센서를 분실하면 보증금이 얼마나 청구되나요?", frozenset()),
    Query("Q16", "결제 후 워크숍 환불 기한과 고객 포털의 환불 신청 절차는 무엇인가요?",
          frozenset({"refund", "refund-route"})),
)
E5_MODEL = "intfloat/multilingual-e5-small"
E5_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"


def terms(text):
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())
    unigrams = ["w:" + word for word in words]
    bigrams = ["b:" + word[i:i + 2] for word in words for i in range(len(word) - 1)]
    return unigrams + bigrams


def visible_chunks(query):
    return [
        chunk for chunk in CHUNKS
        if (chunk.audience == "public" or query.audience == chunk.audience)
        and chunk.start <= query.as_of
        and (chunk.end is None or query.as_of < chunk.end)
    ]


def bm25(text, chunks, k1=1.2, b=0.75):
    if not chunks:
        return []
    vectors = [Counter(terms(chunk.title + " " + chunk.text)) for chunk in chunks]
    mean_length = sum(sum(vector.values()) for vector in vectors) / len(vectors)
    query_terms = sorted(set(terms(text)))
    idf = {}
    for term in query_terms:
        df = sum(term in vector for vector in vectors)
        idf[term] = log(1 + (len(vectors) - df + 0.5) / (df + 0.5))
    scores = {}
    for chunk, vector in zip(chunks, vectors):
        length_term = k1 * (1 - b + b * sum(vector.values()) / mean_length)
        score = sum(idf[term] * count * (k1 + 1) / (count + length_term)
                    for term in query_terms if (count := vector[term]))
        if score:
            scores[chunk.id] = score
    return ordered_ids(scores)


def ordered_ids(scores):
    return sorted(scores, key=lambda key: (-scores[key], key))


def embeddings(model_path, local_only):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(2)
    name = model_path or E5_MODEL
    options = {"local_files_only": local_only, "trust_remote_code": False}
    if model_path is None:
        options["revision"] = E5_REVISION
    tokenizer = AutoTokenizer.from_pretrained(name, **options)
    model = AutoModel.from_pretrained(name, use_safetensors=True, **options).eval()

    def encode(texts):
        batch = tokenizer(texts, max_length=512, padding=True, truncation=True, return_tensors="pt")
        with torch.inference_mode():
            states = model(**batch).last_hidden_state
            mask = batch.attention_mask.unsqueeze(-1)
            return torch.nn.functional.normalize((states * mask).sum(1) / mask.sum(1), dim=1)

    documents = encode(["passage: " + chunk.title + " " + chunk.text for chunk in CHUNKS])
    queries = encode(["query: " + query.text for query in QUERIES])
    similarities = (queries @ documents.T).tolist()
    return {
        query.id: dict(zip((chunk.id for chunk in CHUNKS), row))
        for query, row in zip(QUERIES, similarities)
    }


def fuse(rankings, constant=60):
    scores = Counter()
    for ranking in rankings:
        for rank, key in enumerate(ranking, start=1):
            scores[key] += 1 / (constant + rank)
    return ordered_ids(scores)


def pack(ranking, chunks, budget):
    lookup = {chunk.id: chunk for chunk in chunks}
    result = []
    used = 0
    for key in ranking:
        chunk = lookup[key]
        cost = len(chunk.citation()) + (1 if result else 0)
        if used + cost <= budget:
            result.append(chunk)
            used += cost
    return result, used


def retrieval_metrics(ranking, gold, k):
    matches = [rank for rank, key in enumerate(ranking, start=1) if key in gold]
    dcg = sum(1 / log2(rank + 1) for rank in matches)
    ideal = sum(1 / log2(rank + 1) for rank in range(1, min(k, len(gold)) + 1))
    return (float(bool(matches)), len(matches) / len(gold), 1 / matches[0] if matches else 0.0,
            dcg / ideal if ideal else 0.0, float(len(matches) == len(gold)))


def run(queries, dense_scores, k, depth, budget):
    metrics = {}
    negatives = Counter()
    for query in queries:
        available = visible_chunks(query)
        lexical = bm25(query.text, available)[:depth]
        rankings = {"BM25": lexical}
        if dense_scores is not None:
            dense = ordered_ids({chunk.id: dense_scores[query.id][chunk.id] for chunk in available})[:depth]
            rankings["E5"] = dense
            rankings["RRF"] = fuse((lexical, dense))
        print(f"{query.id} · {query.text} ({query.as_of}, {query.audience})")
        for name, ranking in rankings.items():
            chosen = ranking[:k]
            packed, used = pack(chosen, available, budget)
            packed_ids = {chunk.id for chunk in packed}
            print(f"  {name:4} top={','.join(chosen) or '—'} | "
                  f"packed={','.join(chunk.id for chunk in packed) or '—'} ({used} chars)")
            if len(queries) == 1:
                for chunk in packed:
                    print(f"    {chunk.citation()}")
            if query.evidence:
                hit, recall, mrr, ndcg, all_found = retrieval_metrics(chosen, query.evidence, k)
                packed_all = float(query.evidence <= packed_ids)
                metrics.setdefault(name, []).append((hit, recall, mrr, ndcg, all_found, packed_all))
            else:
                negatives[name] += bool(chosen)
    if metrics:
        print(f"\nAnswerable queries · k={k}, depth={depth}, budget={budget} chars")
        print("method      n     hit  recall     mrr    nDCG     all  packed-all")
        for name, rows in metrics.items():
            averages = [sum(column) / len(rows) for column in zip(*rows)]
            print(f"{name:6} {len(rows):6}" + "".join(f"{value:8.3f}" for value in averages))
    if count := sum(not query.evidence for query in queries):
        print(f"\nQueries without authorized evidence: {count}")
        for name, found in negatives.items():
            print(f"  {name}: {found}/{count} returned at least one candidate")


def compare_query_forms(query, budget):
    chunks = visible_chunks(query)
    rewrite = bm25("워크숍 결제 환불 기한과 환불 접수 절차", chunks)
    deadline = bm25("워크숍 결제 후 환불 신청 기한", chunks)
    route = bm25("워크숍 환불 접수 절차", chunks)
    # Give each subquestion an equal turn, retaining the first occurrence of each hit.
    alternating = zip_longest(deadline[:3], route[:3])
    split = list(dict.fromkeys(key for pair in alternating for key in pair if key is not None))
    print(f"{query.id}: {query.text}")
    print(f"deadline branch: {' '.join(deadline[:3])}; route branch: {' '.join(route[:3])}")
    variants = {"original": bm25(query.text, chunks), "rewrite": rewrite, "split": split}
    expected = len(query.evidence)
    for name, ranking in variants.items():
        candidates = ranking[:3]
        context, used = pack(candidates, chunks, budget)
        context_ids = [chunk.id for chunk in context]
        candidate_hits = len(query.evidence.intersection(candidates))
        context_hits = len(query.evidence.intersection(context_ids))
        print(f"{name:8} top3=[{' '.join(candidates)}] context=[{' '.join(context_ids)}] "
              f"chars={used} evidence={candidate_hits}/{expected} -> {context_hits}/{expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dense", action="store_true", help="also run multilingual E5 and RRF")
    parser.add_argument("--model-path", help="local copy of the E5 model for the dense run")
    parser.add_argument("--local-only", action="store_true", help="do not contact the model hub")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--depth", type=int, default=5, help="candidate cutoff per retriever")
    parser.add_argument("--budget", type=int, default=220, help="evidence character budget")
    parser.add_argument("--query-id", choices=[query.id for query in QUERIES])
    parser.add_argument("--split-example", action="store_true",
                        help="compare three fixed BM25 query forms on Q03 at top-3")
    args = parser.parse_args()
    if not 1 <= args.k <= args.depth or args.budget < 0:
        parser.error("require 1 <= k <= depth and a nonnegative budget")
    if (args.model_path or args.local_only) and not args.dense:
        parser.error("--model-path and --local-only require --dense")
    if args.split_example:
        if args.dense or args.k != 3 or args.query_id not in (None, "Q03"):
            parser.error("--split-example uses BM25 top-3 on Q03")
        query = next(query for query in QUERIES if query.id == "Q03")
        compare_query_forms(query, args.budget)
        return
    try:
        dense_scores = embeddings(args.model_path, args.local_only) if args.dense else None
    except ImportError as error:
        parser.exit(2, f"Dense search requires PyTorch and Transformers: {error}\n")
    except OSError as error:
        parser.exit(2, f"Could not load the embedding model: {error}\n")
    queries = [query for query in QUERIES if not args.query_id or query.id == args.query_id]
    run(queries, dense_scores, args.k, args.depth, args.budget)


if __name__ == "__main__":
    main()
