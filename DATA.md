# Data

This repository does not carry its raw inputs. The files listed below were present locally when the results in the README were produced, and were deleted on 2026-10-12 to reclaim **1.19 GB** of disk. Every one of them is a download from a public upstream source, so nothing unique was lost.

This file exists so that a re-download can be *checked* rather than assumed to match. It records the exact inventory, not just the source.

Upstream sources, with links and licences, are in the README under **The data, verified before anything was built**.

## What was removed

1.19 GB in 195 files.

| Path | Size | Files |
|---|---|---|
| `data/raw` | 1.19 GB | 195 |

## Restoring it

`data/raw` held the harvested National Library of Scotland scans, the EB1911 Wikisource text and the modern Wikipedia pull. Re-run `src/s02_fetch_nls.py`, `src/s03_fetch_eb1911.py`, `src/s03b_fetch_eb1911_dump.py` and `src/s04_fetch_modern.py`, with a contact address in `BTM_USER_AGENT`.

## What is kept, and what was rebuilt

An earlier version of this file said `data/interim` was kept. It was not: it was lost later, and everything in it was rebuilt on 2026-12-30 from the upstream sources and from `data/processed`.

| Path | State | How to rebuild it |
|---|---|---|
| `data/raw` | Mostly gone. Only the Wikisource index (about 30 MB) remains; `data/raw/volumes/` is empty. | The fetch scripts above. |
| `data/processed/entries_*.jsonl` | **Kept** since the original build (the OCR-repaired, segmented entries, about 1.8 GB). This is what lets the rest be rebuilt without redoing OCR. | `s05_segment_entries.py` from `data/raw/volumes`. |
| `data/processed/answers*.jsonl` | Rebuilt 2026-12-30/31. | `s08_answer.py` (see `run_all.py` for the arguments of each run). |
| `data/interim/eb1911.sqlite` | Rebuilt: 36,765 articles of the 1911 edition. | `s03b_fetch_eb1911_dump.py` (downloads the Wikisource dump). |
| `data/interim/modern.sqlite` | Rebuilt: 35,880 Wikipedia articles. | `s04b_fetch_modern_bulk.py` or `s04_fetch_modern.py`. |
| `data/interim/lexicon.tsv` | Rebuilt from the 1911 store. | `s03_fetch_eb1911.py --lexicon-only` (about a minute). |
| `data/interim/chunks.sqlite` | Rebuilt: 2,389,211 passages and the era-locked word-search indexes, about 5.6 GB. | `s07_build_indexes.py`. |
| `data/interim/dense/` | Rebuilt: one meaning-search matrix per era. | `s07b_dense_index.py` (about half an hour on a laptop CPU). |
| `data/interim/vocab/` | Rebuilt: word counts per era, for the anachronism check. | `s08_answer.py --phases vocab`. |
| `data/interim/faith_cache.jsonl`, `retrieval_check_cells.jsonl` | Caches, safe to delete; the scripts refill them. | `s08b_faithfulness.py`, `s07c_retrieval_check.py`. |

All of `data/` is ignored by git, so none of this is in the repository. The results in `outputs/` and the hand-made files in `eval/` are.

## Inventory

`data_manifest.csv` carries every file with its exact byte length and a fingerprint. Files of 32 MiB or less have a full `sha256`. Larger files have `headtail256`: a sha256 over the first mebibyte, the last mebibyte and the exact byte length, which catches a truncated or altered download without rereading gigabytes.

| File | Size | Fingerprint |
|---|---|---|
| `data/raw/enwiki-latest-pages-articles-multistream-index.txt.bz2` | 271.20 MB | `headtail256:19268eeb614ee6e1bdbbfac6bfa413c2b88fb65fcb2f1d5a9a9724b328fef277` |
| `data/raw/enwikisource-latest-pages-articles-multistream-index.txt.bz2` | 29.63 MB | `sha256:2dd7cb2ff024c458390ee6527d284a3ae86bedaeca3bad7c9e9ebbaa98a27c14` |
| `data/raw/volumes/193819047.txt` | 7.85 MB | `sha256:43253aa977e495e3ae9de1be899620d02dc50164530bf5349ad9fd38b016f20c` |
| `data/raw/volumes/190273290.txt` | 7.42 MB | `sha256:cbb03b80b7380ef66c69b56b84646bce264e09c55b36756450bb6a4b427a4ca8` |
| `data/raw/volumes/193819045.txt` | 7.36 MB | `sha256:5e242af50084ffea813c3fd07c9d9d523e36d0224fe8114ff922219c7642113b` |
| `data/raw/volumes/191253817.txt` | 6.96 MB | `sha256:bd32bd0eb1bf582e15f819923407157a1279de6426db0f563c106a5af7e28dc3` |
| `data/raw/volumes/191679021.txt` | 6.92 MB | `sha256:dfdd527273600dd588a48aeca6e2ee6589a0aac255617c81d5c98e83fe43568c` |
| `data/raw/volumes/193469393.txt` | 6.69 MB | `sha256:f0d6ebce66a68d954831d371df7c53549fbd6e04da17fb7428f80123f408bfb6` |
| `data/raw/volumes/193322701.txt` | 6.58 MB | `sha256:36db760b841a714f50c7e90186711500f90890632840255de304520429a3f0fa` |
| `data/raw/volumes/144850377.txt` | 6.42 MB | `sha256:55ddff20dc43d982b0e1cb6efa0b33ba65345aff738a27cb4e3694ed8034e419` |
| `data/raw/volumes/193696086.txt` | 6.38 MB | `sha256:68b05d7f644bfda1cc8413ea475e9069c44b4014f45c4de41d5146d2b7c0090f` |
| `data/raw/volumes/193819046.txt` | 6.33 MB | `sha256:1b6268b56f3cb9b8c95409a2cbedf846565a913ad7f6d69562cae02ed7e64c3d` |
| `data/raw/volumes/193108326.txt` | 6.31 MB | `sha256:917a9b9df4b236e31ef42c01e63470c38f28a1bee7e6c61bf9719ade84be1037` |
| `data/raw/volumes/193916150.txt` | 6.24 MB | `sha256:85ead6e48ff819c19c2389c34cb31d0f9df4aee1148b42507d010f4b682541f3` |
| `data/raw/volumes/193913444.txt` | 6.20 MB | `sha256:365dae499f646d127cdaa2c5c3a61b9ebd48637c11ee12ce0432b9c1c0b33c55` |
| `data/raw/volumes/193108325.txt` | 6.16 MB | `sha256:10a80c377c830e372d99e7453e5ed490ec94a7253dc8faa21814c8b57b8c4a6d` |
| `data/raw/volumes/193322700.txt` | 6.15 MB | `sha256:ffc5acd3f2996516985df35bc24bf77d64edf615babad984e393836995f07889` |
| `data/raw/volumes/193322699.txt` | 6.15 MB | `sha256:a65f4fe9338c3ab86d20aec7f56f61b9d9fc09fadeecdace89356948d2d3ed70` |
| `data/raw/volumes/193696085.txt` | 6.10 MB | `sha256:db87abcb1b8d79504a84e577073e78c24b5e203bc560fb6c0bd39bfef733e16a` |
| `data/raw/volumes/193109115.txt` | 6.07 MB | `sha256:c794b0d7184d230af582fe8481cd1361cacda78f2e6369841d1e5656393a8e9c` |
| `data/raw/volumes/193469091.txt` | 6.07 MB | `sha256:ca9b476a67e521c00166366d65e4abc181505eacd984f49d10bd21fb7f578b01` |
| `data/raw/volumes/193322698.txt` | 6.04 MB | `sha256:9f7805fcc8f48b5669b0a4598b6490812016f677076eeb6e70849ffca86049ea` |
| `data/raw/volumes/193322689.txt` | 6.02 MB | `sha256:9a6ae7c85d41002038ce88253c9736fbb59ac5a97d4bb6cf8e9e14dcf2fb92c4` |
| `data/raw/volumes/193469092.txt` | 6.01 MB | `sha256:ad30f3803515fe73e0529637e9325b18ff7467319d4a81fdc1bccef3de420927` |
| `data/raw/volumes/193108324.txt` | 6.01 MB | `sha256:9d03e54e9f7290d568330c624773a00cfff5e44dec81c5378f9bea7dbe3fceeb` |
| `data/raw/volumes/193057501.txt` | 6.01 MB | `sha256:3de838df6e8f43ed5f03fd63a01479733223fb5cb1aa3bf653e0610c14157b8c` |
| `data/raw/volumes/193469392.txt` | 6.00 MB | `sha256:8b65e25ccd27934061ddc38b2ca8540146163e6bee911fdf6545a1ab8a9d4342` |
| `data/raw/volumes/193592632.txt` | 5.88 MB | `sha256:1dbdb2fb023abd8c1e935b84d82e2757aa56e76d544cb07fd554053d362e3ded` |
| `data/raw/volumes/193696087.txt` | 5.87 MB | `sha256:4de9704fb21390896da5bfcd8ffcb7da0dbe95182c0be760583fa6e233799a12` |
| `data/raw/volumes/193696083.txt` | 5.87 MB | `sha256:b17f70690afd9faa6ff49dc26637a14202d46867b28d8872b13de9fb59efadf0` |
| `data/raw/volumes/193109113.txt` | 5.86 MB | `sha256:fb3a340ff7b7dcb03de5c6c6c7a7fea653e917da101bede0f2e383f25d6403c0` |
| `data/raw/volumes/192984259.txt` | 5.86 MB | `sha256:ef1ff615bdc9f53821076266c27bdaa739d3f559f657d0c97cb6cbe1c36ef786` |
| `data/raw/volumes/193696088.txt` | 5.85 MB | `sha256:c3b1562249b7f894185f695e163548cccc8847fe7c8b5b70411cec3d1ae6d4a8` |
| `data/raw/volumes/193109114.txt` | 5.84 MB | `sha256:b1be0bad390202965d7eaa5ffb13de275ff18a7d33652ee4b82fc0e96dd3dcd3` |
| `data/raw/volumes/193322688.txt` | 5.83 MB | `sha256:115d4de85e8957d4681a008865bdd394325f758d6c4756ceba6fb0e8fb689878` |
| `data/raw/volumes/193469090.txt` | 5.81 MB | `sha256:7a12df926c278126a286722c8b75bea4ee68d90a957067efbb3f9a37cb92d2eb` |
| `data/raw/volumes/193638940.txt` | 5.79 MB | `sha256:aca472adbc496c9c2c608a758f299738afea06a3606f5f593d88c153c8e6d2ef` |
| `data/raw/volumes/193108322.txt` | 5.75 MB | `sha256:49225973ef1a56a74410a7c30a2c7139c54d8dc442e64db9f6965bdb16a969ba` |
| `data/raw/volumes/193322690.txt` | 5.71 MB | `sha256:078f879f7e3905900559f2784cfb5780af9047b1f420cb219d023bc8ab4843bd` |
| `data/raw/volumes/193108323.txt` | 5.70 MB | `sha256:0cbc9adee2e0d17474e6d1e3e9e6190f1886ed6c7e7e52c2e28484cbc858380b` |
| `data/raw/volumes/193057500.txt` | 5.70 MB | `sha256:37a06c2d5fe24a904aa374ada3f832a7b9fe64966656a09f5129a445d7effedd` |
| `data/raw/volumes/194474782.txt` | 5.69 MB | `sha256:1aae3d4027a5f324ea81ef607e5a24ad86019ac3b155a1719090148779f8063f` |
| `data/raw/volumes/144850376.txt` | 5.60 MB | `sha256:1bc75950dc258646a539c95a867fda7c7ccb2e3cbb4a72f26176a7a985149bff` |
| `data/raw/volumes/193696084.txt` | 5.58 MB | `sha256:69b03c27587f562ee5dee7e76b442594a8cc5973ff8cd9964825b239826d40e5` |
| `data/raw/volumes/193819044.txt` | 5.52 MB | `sha256:28c8aabcd9c988f71fed48719721f41fa8e151a1aeaa9023e6631c57217b4740` |
| `data/raw/volumes/193819043.txt` | 5.52 MB | `sha256:9d7013db1fd59f579a529e632c738ad5db1ce52824534dd787c3d57440d96f38` |
| `data/raw/volumes/192693199.txt` | 5.45 MB | `sha256:3943ab1358f8fe17729b875eab8c870d86c4523265b40b8a7d1e4fa8c363aca5` |
| `data/raw/volumes/190273289.txt` | 5.43 MB | `sha256:6951c60f3a4533cbc31466240e3afec9b4c10a37d7cab1cd88b8096aa2580a25` |
| `data/raw/volumes/193109107.txt` | 5.42 MB | `sha256:b285e91cbbfc14afc1ec96df0f39dfefb2951650895c911a5b928cbd1d149230` |
| `data/raw/volumes/191253800.txt` | 5.42 MB | `sha256:14a8edf83d5243ba91112e1f7cde532d2d3456d8a4c9bc4ced4eb511f75edf75` |
| `data/raw/volumes/144850367.txt` | 5.41 MB | `sha256:fca46cc844e7a7e141a1b916cd8057d6bbd8da5828e25b29ce91703b3a0b916d` |
| `data/raw/volumes/144133902.txt` | 5.39 MB | `sha256:ddb313af1fbbe4a0180257ceaf743ae94858625f0de2c6184840148edc9d89f3` |
| `data/raw/volumes/191253814.txt` | 5.35 MB | `sha256:c13d9615780440ca5eed5b172dced9e0c36829dd5b242b296898d759926783fa` |
| `data/raw/volumes/192984256.txt` | 5.33 MB | `sha256:0919ed3e66c95f1f07964e03dec16a4f67d38c5060ae0862dda83975c258d59f` |
| `data/raw/volumes/191319917.txt` | 5.33 MB | `sha256:f1af9d01209ab8c29a2ff80a571570326e7537900acc14e26e9fddfcc72370ed` |
| `data/raw/volumes/192015834.txt` | 5.32 MB | `sha256:e2a2fc840f01eff71e10a710aa1be9f405b276437a651cd004fc08c27c330689` |
| `data/raw/volumes/191253810.txt` | 5.31 MB | `sha256:95ec01d6b4dea9e9b6b80440c8ef65083b62b5c5bd86a9a9df708245d53cb848` |
| `data/raw/volumes/191253803.txt` | 5.31 MB | `sha256:4749afc79964ed04d34528619cf613f3f47c89c9533d00c6eeef23e892563922` |
| `data/raw/volumes/149979622.txt` | 5.30 MB | `sha256:0264bc1458f70497246f63bd71c42c3fda181c77e8822d6584d8dc07727557e5` |
| `data/raw/volumes/192692638.txt` | 5.30 MB | `sha256:925d08cdcc1c79a68f8280872ae4771084a5dc1701b632e16f0a967f67fb98d2` |
| `data/raw/volumes/192015837.txt` | 5.29 MB | `sha256:899dd05a245cf7cfca52df155411db0dc51abf24be488f6fb8d3d46d340b3a7d` |
| `data/raw/volumes/192200897.txt` | 5.29 MB | `sha256:d71725d77499fe9da443df64e6bf22fc161f12d3906773272ca86bd39c60b6a5` |
| `data/raw/volumes/192015838.txt` | 5.29 MB | `sha256:5d1c1a812bfb447334aa301faac0908c0ec00890e284421ccee4b3437c7db2c3` |
| `data/raw/volumes/192547783.txt` | 5.28 MB | `sha256:e53c903f92f0ec042f3f39c6ce9e9f621e0886c43ad92aed8099f0c5e24ee840` |
| `data/raw/volumes/191678899.txt` | 5.28 MB | `sha256:bcfc8124b2574162316787c00d3748fd24b9effaa46f4499343734c488f45da1` |
| `data/raw/volumes/193696081.txt` | 5.28 MB | `sha256:cca71a169876e2a00ca450f35b435b00ed66fd89a81d36b1b20c1055d3e58b37` |
| `data/raw/volumes/193322691.txt` | 5.27 MB | `sha256:bde564737af7f41d21812bb93ee4960aa0aea2559ae76514ce0ee33c34d3e18b` |
| `data/raw/volumes/191253809.txt` | 5.26 MB | `sha256:fea723cde778d903435501ca29b2f2777b2dd946f43596faeb2fc797ae46817d` |
| `data/raw/volumes/191253799.txt` | 5.26 MB | `sha256:ee3baa9e0d8f41646526e924b0e8ae97ad3e50e2570c1fad5f9d74253e8bc110` |
| `data/raw/volumes/191253822.txt` | 5.26 MB | `sha256:91406d285ec2c5ac4d4e22c860c2a1c21416299dcdcac57d0b0e51d014998c9c` |
| `data/raw/volumes/191678897.txt` | 5.25 MB | `sha256:0f303e6802ef9b6354f776cf0c617fce1dfd527952a9a3c70216d68518f7897f` |
| `data/raw/volumes/191253805.txt` | 5.25 MB | `sha256:9c49f3aa1474f975e7b1955e070f2929a57a50e5eb18afa2137cfb1aa43a30e7` |
| `data/raw/volumes/149977873.txt` | 5.24 MB | `sha256:1c6fe62662aeb08e7bcc133347b0aa0f7b48b2bfb246a173ae2bb6626f13ca43` |
| `data/raw/volumes/144850374.txt` | 5.24 MB | `sha256:595c60871904da8ce90584776edb10283e177ee34872d98b4fbce02462d3a58c` |
| `data/raw/volumes/191253808.txt` | 5.24 MB | `sha256:15d09d23a32bf4be8179fc1ac0802d99534ac68374aaa915bc5ba8068a86f75c` |
| `data/raw/volumes/149983206.txt` | 5.24 MB | `sha256:2356d800fe36b2268bd66ae0260087be5964526eeb62b20ffb87d482d810da63` |
| `data/raw/volumes/149979156.txt` | 5.24 MB | `sha256:6c78165a452a9b0e07dd9d9f2b6aca7cedda084013816dfa847e2b1c518768ce` |
| `data/raw/volumes/191253807.txt` | 5.23 MB | `sha256:fcd6f6ad9cfe5253b8309877d02952a8b8a8d04cea879f00fff3a336e5f11f50` |
| `data/raw/volumes/191320009.txt` | 5.23 MB | `sha256:b9a03885fec156b9f635237d09c374fa69f7d9dac2a1f94411c40a539a85f0c3` |
| `data/raw/volumes/144850373.txt` | 5.22 MB | `sha256:eb57a50fb8fe0d41690833de6e9a79e84b8564dc4346f28adf385dbce0ff166c` |
| `data/raw/volumes/191253802.txt` | 5.22 MB | `sha256:34f38f2a1f8b75585945e8b1351dd7ac43bee5774bc2aaa6dd273b9076e64f93` |
| `data/raw/volumes/192200899.txt` | 5.22 MB | `sha256:63670533bc5efaaec01f5a7e0d4c3e3efe9389d170c65904f45ae4b654e041eb` |
| `data/raw/volumes/192547787.txt` | 5.22 MB | `sha256:0e8f9d5d93b3208b001d37655f19ef3426a6310a5bc5abb59f554f312f51a871` |
| `data/raw/volumes/192547779.txt` | 5.21 MB | `sha256:383dd0cabd714f01a2c5c9bbddf3ad1342935b5aa9a2c14d2f6f578a75d6ac1a` |
| `data/raw/volumes/149982181.txt` | 5.20 MB | `sha256:32e38052d3870cf2c7fe4822b2ff8ca4bdc41074b49b08ca882d44225006bc4b` |
| `data/raw/volumes/149978642.txt` | 5.20 MB | `sha256:bfe1639b207b11badf73f2797166e798d6c37037b748f2f0220ccc556883e7a1` |
| `data/raw/volumes/192547785.txt` | 5.20 MB | `sha256:fb8255282d1e53d416d40b0a5d0f1d89601760652b271982d92b4383b53c66b5` |
| `data/raw/volumes/191253798.txt` | 5.20 MB | `sha256:883621eae9ba1d8fb58e5891f4e962620e6a6aea1ccfd717379bbf9aa49287cb` |
| `data/raw/volumes/144850375.txt` | 5.19 MB | `sha256:ee1f4a391cce19e6c43be5d009627a6ff9f02fe68c5f25a4a965b335c45f8db5` |
| `data/raw/volumes/192984258.txt` | 5.19 MB | `sha256:ed9a99103fe2d295432e76b5e22828e6f95298534778d76a7409138130bc56d9` |
| `data/raw/volumes/192693396.txt` | 5.19 MB | `sha256:c9f7ae1d801d5e3cb54e4da0bc05bdd049d5e0a61d568f41626bdf122c431922` |
| `data/raw/volumes/192984257.txt` | 5.18 MB | `sha256:468f314f00e9c3af0791671bcd8637fea0a91791c30fe31c2aaeb8129fd62b63` |
| `data/raw/volumes/193057497.txt` | 5.18 MB | `sha256:1d88c62aee16c7585787f23685f805acfc7453ab6b962cd90d3d133b54d647d0` |
| `data/raw/volumes/149981670.txt` | 5.17 MB | `sha256:bcd3a697926f54d196a12d553c70bfeeb7c34815b5ef84f4c5b47e509aebcdcb` |
| `data/raw/volumes/149981189.txt` | 5.17 MB | `sha256:93b5f73f710adbcd010d682f9c3ba8ea039a8c43aa27421d711dbece479a973d` |
| `data/raw/volumes/192547778.txt` | 5.17 MB | `sha256:aca306ddb5ad77ec65fdbefc8d9f7115f53eea07b7f02dd284b79f46522f5ecd` |
| `data/raw/volumes/191253824.txt` | 5.17 MB | `sha256:996b2f621e0ec8b45dbab5b12bfbb495929e14f2938a44f8f157b366d5b3f724` |
| `data/raw/volumes/191689062.txt` | 5.15 MB | `sha256:56e75142a6c47ba2a1efa7d057ee777b111fbbe72a8ed75aa99d4fc41abffe6c` |
| `data/raw/volumes/149977338.txt` | 5.15 MB | `sha256:08daba5ebb9e140deab7b2048a1added757255bcfd9b2e35d26a93ba8f2df7b2` |
| `data/raw/volumes/194167545.txt` | 5.14 MB | `sha256:1c629cd377ab5fa651f11b53cfcf61e84bf24bd1054a3ad45ff262bc65b88c88` |
| `data/raw/volumes/191253835.txt` | 5.14 MB | `sha256:c781f24a1880be759f2100756c61f4fbfdc375cb2f76200969035c9019f89f30` |
| `data/raw/volumes/192547784.txt` | 5.14 MB | `sha256:b202a60c39dabf971a81394b351ea5482fcf554cf7e5abfc24d96d71b1709bc1` |
| `data/raw/volumes/190273291.txt` | 5.14 MB | `sha256:7f258af071492e81a44e115dfb372dab8e0886c79b7b61a533592a1c7743284d` |
| `data/raw/volumes/193109108.txt` | 5.13 MB | `sha256:d9f4b007d32ef1d214d9fcb6fc652333dd085c826ccb1b48634a4b62930b92c0` |
| `data/raw/volumes/192200322.txt` | 5.13 MB | `sha256:2611441a3004cb4a9dbfd23f84c4a32b83575df62802fd21203e43a4706e1644` |
| `data/raw/volumes/193696080.txt` | 5.13 MB | `sha256:a9f14ec92d9d1d4295a65a9430b82d806fead980517791affa814f02bfbfff63` |
| `data/raw/volumes/193108318.txt` | 5.12 MB | `sha256:c7e89e33cd1cfb48f259c075f6d9dee6f2c01c043ca82bac3a5d022fb6e77456` |
| `data/raw/volumes/192547782.txt` | 5.12 MB | `sha256:40c172739c4d0fb12d6d5199b6375171f96ee2ffa76405d41a34e5ed40f75d1e` |
| `data/raw/volumes/191253801.txt` | 5.12 MB | `sha256:2c765babeb76b23d6f896a4e78e72724668d1426e6eea816885ff947feb4206b` |
| `data/raw/volumes/192984255.txt` | 5.08 MB | `sha256:d78f5bfe6cc3854c6a564a4eabb5e3d3c76975c25331b808d83263f4c967eaa7` |
| `data/raw/volumes/192200323.txt` | 5.07 MB | `sha256:2735631da6dd248d622e6c8849a0e77de31fe62606303b53354317ddbcceec8c` |
| `data/raw/volumes/144850378.txt` | 5.07 MB | `sha256:b7cf525a16e4bdfa85d2de5afcbd02e7741313de6d7f71087a45e0fbef999c30` |
| `data/raw/volumes/192200898.txt` | 5.06 MB | `sha256:700649616e3a689c42fcf37798ad57252a4e0cfc5c321ca10a78a308f55aaa30` |
| `data/raw/volumes/192016229.txt` | 5.06 MB | `sha256:9d8a89a510be768ba511719c26ae00cde90619a9e29a7ae80e42cf6fc05648f8` |
| `data/raw/volumes/144850379.txt` | 5.06 MB | `sha256:d7107b2ade6b4eaf69f694ad90b31085daf202d4c612057b3cdfe7dddbe161f0` |
| `data/raw/volumes/193109109.txt` | 5.05 MB | `sha256:9b82a738232be3fddc86e2bd6d794f068fc8aae6c0b6808756f423b5435a7843` |
| `data/raw/volumes/192547781.txt` | 5.05 MB | `sha256:7e6a8e9bab0b7c2a1ee3034100074035cca609e266b5b557b5c01db2cd0ba09b` |
| `data/raw/volumes/191679036.txt` | 5.05 MB | `sha256:0226a61660d9b62a539e8187118ea6d638bf43faee6080085e6b43a8994708d4` |
| `data/raw/volumes/192015835.txt` | 5.02 MB | `sha256:6763ddd2b7fec057215ce1a01de856f12f956f54ff635523c12f1458e0b3341c` |
| `data/raw/volumes/191253806.txt` | 5.02 MB | `sha256:908db58ba4e620e2ff5a2afff65cfffa6e3c674d8f84baf75309bbeb2fb93b37` |
| `data/raw/volumes/191689063.txt` | 5.02 MB | `sha256:d71a0c70b8efe2525e1025014427eb8599fa59829adb83832a0e7830173ae1f2` |
| `data/raw/volumes/192200061.txt` | 5.00 MB | `sha256:f59218dad38160d57855477b3d1bf208a8ca571396ef4be5ce65c2a3809ad2c5` |
| `data/raw/volumes/191689064.txt` | 4.97 MB | `sha256:a610d2a2795f9686acea4d873c06e176add413f47ce369c6c125f8e1c5cc3c58` |
| `data/raw/volumes/192200901.txt` | 4.96 MB | `sha256:f1ab0c295cbecfdefcd65abe46f2644d5da009dfd7604fa0c573d51f0f22249b` |
| `data/raw/volumes/192984254.txt` | 4.96 MB | `sha256:f22312b6d3acbdbf4178717052120466629f2f0b11562c46fca5a7fdcc5360cd` |
| `data/raw/volumes/192692756.txt` | 4.94 MB | `sha256:2354c9b6305912af843ca5c454fc5829d1bd31b892a9da82d3736d0a477e8d04` |
| `data/raw/volumes/191253804.txt` | 4.91 MB | `sha256:4368ef1bc57031728f1a3fcef116bbc162512ddb33c220b9c7d1e53da479554c` |
| `data/raw/volumes/144850370.txt` | 4.91 MB | `sha256:e3d10231348b17bbc3e5556ffb603a5666279140b045b839a8da1567f16b74c2` |
| `data/raw/volumes/149982692.txt` | 4.89 MB | `sha256:d82c3991a84bfc4309e12128426661340f97aa3668847bdc97f78c93e01d6893` |
| `data/raw/volumes/191679033.txt` | 4.83 MB | `sha256:b7937cfb8b6ad451ba5a5e9f068bad1e9a2485c068f9834bd9da02b787941427` |
| `data/raw/volumes/192200662.txt` | 4.82 MB | `sha256:14d1733181c55bf8e7c133ddad3321864778be975e861c1c7fe8c915d25c204a` |
| `data/raw/volumes/192015836.txt` | 4.81 MB | `sha256:5c2791ec5d6df22647882cbd386921eb824a598485fd9f489122641f2787adb4` |
| `data/raw/volumes/191678898.txt` | 4.80 MB | `sha256:b5beec482b5568ead36037109e8dc6bf2d9320df8381049b5a1692b9b926f086` |
| `data/raw/volumes/190273372.txt` | 4.78 MB | `sha256:e0a80485b7f0ccf7d0b1619abca2160fb5543ce83b79df61d29852b294dd4624` |
| `data/raw/volumes/191253823.txt` | 4.78 MB | `sha256:a71b549c1e56edbfe54dc60fca876856bb0d4924a9505a20620f72e3232b2447` |
| `data/raw/volumes/192984260.txt` | 4.76 MB | `sha256:dba8570466895c7a601d4eac7ad28982d07cd2c142d4d0689cb55dea226ea4f6` |
| `data/raw/volumes/144133903.txt` | 4.72 MB | `sha256:7bf468afab15c03d908e35079885c94b94f655be35bfe680038af90efbda9111` |
| `data/raw/volumes/192200900.txt` | 4.70 MB | `sha256:41da0396638e9154d051ebf571b267874a87b267c9ddcf9df44869404ac346f1` |
| `data/raw/volumes/191689065.txt` | 4.69 MB | `sha256:b8ed1de48f9dc21c428a5f78544d0558d9cfa0328eca1db8e97065be57f65866` |
| `data/raw/volumes/192016360.txt` | 4.67 MB | `sha256:cbc1589a4806b0a0c919f19c2d93e9989b5c0a240056378c0a81587b37e25506` |
| `data/raw/volumes/193108321.txt` | 4.66 MB | `sha256:80f4d2583a0eb35f821cfde01eeaf6cf3b7d57d22725ddd1e3cbd6a0c3cb65fc` |
| `data/raw/volumes/193057499.txt` | 4.65 MB | `sha256:ba2c9b9ef79559eaa893e0e2f03177fe61dbf03574d43655d905e746d0c72513` |
| `data/raw/volumes/144850368.txt` | 4.64 MB | `sha256:5a8b9aaef355bc7172ac2d3e9d5d8667b17084f611585ea331d91b88454b49ce` |
| `data/raw/volumes/192693395.txt` | 4.57 MB | `sha256:f4b7412221cf504ad44fe24d61a9c90bcc61846b7ab10ac6169e2a1ac311b385` |
| `data/raw/volumes/193109112.txt` | 4.56 MB | `sha256:8cbefd03a2df3f2c800666e9a431639e54d70efd3514f5645900bed5df683bd2` |
| `data/raw/volumes/193108319.txt` | 4.56 MB | `sha256:54230c6e426983eaa4ab33e22cc5f3627889c5810f9fbd94cf027755d05500c2` |
| `data/raw/volumes/193108320.txt` | 4.41 MB | `sha256:9da198f8f3e7466f9cf97e5972d576be28739f2e23bbc9b901c666de823dc99d` |
| `data/raw/volumes/193057498.txt` | 4.40 MB | `sha256:4544d67f0081cf5503ff7fdc782e392c60ba5661a8f4e24b63dfb0dbc6f9eb8c` |
| `data/raw/volumes/192146221.txt` | 4.36 MB | `sha256:d9ba59c868740d058593e6d786207b8525cb7ef3d5b0c54395d482c8afbbe6e7` |
| `data/raw/volumes/192547790.txt` | 4.32 MB | `sha256:9eaf443e48de70b27334e6109abb821577e7106051c3d692b89af1657b54a85b` |
| `data/raw/volumes/193696082.txt` | 4.32 MB | `sha256:7a476f6f9b5e5d963f83db8ca01d3008675ba654d0e3c3d1512d0a0b7d2abffa` |
| `data/raw/volumes/192547786.txt` | 4.29 MB | `sha256:7db87cff9062b2b472701ab658238fbc59bf958623aa51731ec26c61558189dc` |
| `data/raw/volumes/192547788.txt` | 4.29 MB | `sha256:54dd0b622d413cbf07af49ba058a8ab5a01bbe2caa914530cfe2dcf719af5792` |
| `data/raw/volumes/144850366.txt` | 3.84 MB | `sha256:8521491093132d77731e90256419b6ae4881cbbaf49c354a04303d343be82d58` |
| `data/raw/volumes/144133901.txt` | 3.80 MB | `sha256:63fb081b407d8df5207a7eb3563662fa0ea88d43ab88952d02be376e6fe7916a` |
| `data/raw/volumes/191678901.txt` | 2.70 MB | `sha256:620a2782a925277f3d74dad2c2cecf267a068b3daba05ec7c8e2ea73066fac8f` |
| `data/raw/volumes/191253826.txt` | 2.68 MB | `sha256:14b7934b429c31f0b44d660774ca11b8e01fbb3f3c7278860ecf05810761faf1` |
| `data/raw/volumes/192692194.txt` | 2.68 MB | `sha256:2dd2e5f424d89563bfee8ef19be3f0cbe2b83f1d6afb2be005dbb9ce69f745b8` |
| `data/raw/volumes/192692190.txt` | 2.67 MB | `sha256:cd470078fc3602f0fd53a7522800153ebecdab5cf737ad48aae05c161a89cfcc` |
| `data/raw/volumes/193108317.txt` | 2.66 MB | `sha256:2c73d4bbae7f9d96d752f70351a874efe38a2b1a3ac9a1ed82e5bdf9afe90ef5` |
| `data/raw/volumes/191689061.txt` | 2.66 MB | `sha256:405df670ec296f4e9d42c60da6496a8825ead676a9949616194b1902a7c25162` |
| `data/raw/volumes/191253836.txt` | 2.66 MB | `sha256:8c8cbf5bfbc93f474d92a5ab5aef2d7b00c96666cdaff13064ebb24d5b909556` |
| `data/raw/volumes/191320558.txt` | 2.66 MB | `sha256:ec98464d160194846c2da6a3bbb51ee32409902efa45080fa13e1059834ffd00` |
| `data/raw/volumes/192692195.txt` | 2.66 MB | `sha256:8b9156ba7047c109dc9ea9ea62f1254faa934a52928664d17b29f408be073cfc` |
| `data/raw/volumes/193109110.txt` | 2.65 MB | `sha256:1353270c26f11a5fc4eacf41a01d74b426b39c08ba2f545c553ec8e0370c9544` |
| `data/raw/volumes/191253818.txt` | 2.65 MB | `sha256:8ce44941e11751bfdec14bde4c4fecf899922db33f655301cc464e66865f0f47` |
| `data/raw/volumes/191689060.txt` | 2.65 MB | `sha256:b4012ce27b68b20b22d173c28074c010f3ab4dc7dfefd09afec0d80f691c5c2a` |
| `data/raw/volumes/191678900.txt` | 2.64 MB | `sha256:2cd13ae0ee44558f840004b836db7a308b4e899a1b291569c222bd469797892e` |
| `data/raw/volumes/191253837.txt` | 2.63 MB | `sha256:3be5a5fe215849dfddeb0e60951dfafbff3d4ac9e4ed01c5d3dde20ff331df0e` |
| `data/raw/volumes/191679019.txt` | 2.61 MB | `sha256:82ccc85f860328060f6da6b55c9c7f76c6a1279ffdd8a73f02cd1ae2935105a0` |
| `data/raw/volumes/193109111.txt` | 2.61 MB | `sha256:b0f0bb9635beb0d6652d57a4b4f7aaa1d7b62cea0954abb52c5545e27653e9aa` |
| `data/raw/volumes/191809865.txt` | 2.59 MB | `sha256:805c63bc1eb476612ddd5db4a1764582366565820a10e57d9fbb2e7c2ee4cfbf` |
| `data/raw/volumes/191678903.txt` | 2.59 MB | `sha256:703cc63bfc3448b09c0667b6b4c88a8023e1246bda7ac91b8d9d0c5d0a97a97e` |
| `data/raw/volumes/191320556.txt` | 2.59 MB | `sha256:a4be38dbc47b8f533f9d45ca8fed6b8b14007cdda0d659d456971ff6ac07ee99` |
| `data/raw/volumes/191679020.txt` | 2.58 MB | `sha256:0d544d118f052c53b51bec227acbe268ba70b5fd2b8c0a20d826e8c3bc712317` |
| `data/raw/volumes/192692192.txt` | 2.57 MB | `sha256:9a8cad87a8dabeecf340fe42c91e3d0e9769824ba0743d6000522417bc90990d` |
| `data/raw/volumes/192547777.txt` | 2.57 MB | `sha256:0226e8607609a90980ff6313772765295f52e213658b02803d8437a8ae70e5a8` |
| `data/raw/volumes/193108316.txt` | 2.55 MB | `sha256:7acc107592e1bb0c329818063deb0a6fc385764685561046c78065b8f88e91f0` |
| `data/raw/volumes/192547776.txt` | 2.55 MB | `sha256:043e6af6f1ed84bc1b4d731280586939a7fb83f9d018ec75606f0b481dc233d5` |
| `data/raw/volumes/192545784.txt` | 2.55 MB | `sha256:8d5b473f324a70219517951f59bb5baf38dbf824c497283a8b5541d461b16867` |
| `data/raw/volumes/191320559.txt` | 2.54 MB | `sha256:483bd0f001e42ffeeb857fe1b196b3f727c2c70b3b6ddf1bc07904dcc33ad9b4` |
| `data/raw/volumes/192692191.txt` | 2.54 MB | `sha256:abee8fe129edaa89903be4bd7e0da0ae796e944d19f2d23a697041c90c439395` |
| `data/raw/volumes/191809866.txt` | 2.54 MB | `sha256:e1ec1fd8e6e95db431b60952e881d3c84a693e6b51fd13bc77b3a155df3e6197` |
| `data/raw/volumes/192545785.txt` | 2.52 MB | `sha256:7f6a24c48368bb49fd0d3fa46484aa0f0af03dc196eea4388e60b1dd7a7955e9` |
| `data/raw/volumes/192545783.txt` | 2.48 MB | `sha256:1b64b40bf225376606499de02ca7eca2f886da63c31fcab08736b74048003f77` |
| `data/raw/volumes/191320560.txt` | 2.47 MB | `sha256:cd5df47f9562d19c30acd3c79b341756313278895374869343ecfd50b4ed5107` |
| `data/raw/volumes/192692193.txt` | 2.47 MB | `sha256:4047bbf77a6867c481aabf8e577fb9b5ee0ceb37445424644a86ed077f90a9f5` |
| `data/raw/volumes/191678902.txt` | 2.46 MB | `sha256:694c51d991af8fa1621cbb097ffa7327547d675d9d6f209bd045ffb62a049d86` |
| `data/raw/volumes/192545786.txt` | 2.45 MB | `sha256:bcd1f9d16aafdde94ffdaf3a97ff69bc5e274b9a5c2424b7d50ded56d2cd6c9d` |
| `data/raw/volumes/191253819.txt` | 2.40 MB | `sha256:f74f254b46d980e1a685df09eab6eb25db800e39d0c8c00af323990bafe247ca` |
| `data/raw/volumes/191320557.txt` | 2.37 MB | `sha256:f67874346a80d6c7d453c39497ffb0e72eec938685d69fbe20b7b724b46f364f` |
| `data/raw/volumes/191253839.txt` | 2.35 MB | `sha256:4ae0b31cda31e2a05236deaa26ac36f49fbe3ea6d59e6b3e56cee5c91b7e6671` |
| `data/raw/volumes/191253838.txt` | 2.34 MB | `sha256:4fd5d20ef2cbb33bba43ee5b524dbb8430689d5b58438e9c24cadc3029829332` |
| `data/raw/volumes/191320561.txt` | 2.34 MB | `sha256:edf094190889c50ab0f8251293f953719c80d3282ec451a24a3d723d449faee9` |
| `data/raw/volumes/191253825.txt` | 2.15 MB | `sha256:0e2f97bd9c857678fc8ced0872b4d048add43889193a1ed89ac0c8cfdd60286e` |

A source that is live rather than a fixed release will not reproduce these fingerprints. Where that applies it is said above.

