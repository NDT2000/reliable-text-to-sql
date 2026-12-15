# Spider subset

A fixed subset of the Spider **dev** split, used as this project's evaluation set.
Licensed under CC BY-SA 4.0 — see [LICENSE](LICENSE).

## Source

- Dataset: Spider 1.0 — https://yale-lily.github.io/spider
- Citation:

```bibtex
@inproceedings{yu2018spider,
  title     = {Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task},
  author    = {Yu, Tao and Zhang, Rui and Yang, Kai and Yasunaga, Michihiro and Wang, Dongxu and Li, Zifan and Ma, James and Li, Irene and Yao, Qingning and Roman, Shanelle and Zhang, Zilin and Radev, Dragomir},
  booktitle = {Proceedings of EMNLP},
  year      = {2018}
}
```

## Provenance

| Field | Value |
|---|---|
| Downloaded on | TODO |
| SHA-256 of original `dev.json` | TODO |
| Questions in subset | 200 |
| Selection method | TODO (random / stratified by difficulty) |
| Seed | TODO |
| Databases included | TODO (count of distinct `db_id`) |

## Changes from the original

TODO: e.g. "Selected 200 of the 1,034 dev questions; kept only the databases and
`tables.json` entries those questions use. No questions or SQL were edited."

## Layout

TODO once the subset exists. The full download goes in `raw/`, which is git-ignored.
