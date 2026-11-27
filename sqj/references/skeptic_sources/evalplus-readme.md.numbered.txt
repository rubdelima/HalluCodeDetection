000001	# `EvalPlus(📖) => 📚`
000002	
000003	<p align="center">
000004	    <a href="https://evalplus.github.io"><img src="https://img.shields.io/badge/%F0%9F%8F%86-leaderboard-8A2BE2"></a>
000005	    <a href="https://openreview.net/forum?id=1qvx610Cu7"><img src="https://img.shields.io/badge/EvalPlus-NeurIPS'23-a55fed.svg"></a>
000006	    <a href="https://openreview.net/forum?id=IBCBMeAhmC"><img src="https://img.shields.io/badge/EvalPerf-COLM'24-a55fed.svg"></a>
000007	    <a href="https://huggingface.co/evalplus/"><img src="https://img.shields.io/badge/🤗%20Hugging%20Face-evalplus-%23ff8811.svg"></a>
000008	    <a href="https://pypi.org/project/evalplus/"><img src="https://img.shields.io/pypi/v/evalplus?color=g"></a>
000009	    <a href="https://hub.docker.com/r/ganler/evalplus" title="Docker"><img src="https://img.shields.io/docker/image-size/ganler/evalplus"></a>
000010	</p>
000011	
000012	<p align="center">
000013	    <a href="#-about">📙About</a> •
000014	    <a href="#-quick-start">🔥Quick Start</a> •
000015	    <a href="#-llm-backends">🚀LLM Backends</a> •
000016	    <a href="#-documents">📚Documents</a> •
000017	    <a href="#-citation">📜Citation</a> •
000018	    <a href="#-acknowledgement">🙏Acknowledgement</a>
000019	</p>
000020	
000021	## 📢 News
000022	
000023	Who's using EvalPlus datasets? EvalPlus has been used by various LLM teams, including:
000024	
000025	* [Meta Llama 3.1 and 3.3](https://ai.meta.com/blog/meta-llama-3-1/)
000026	* [Allen AI TÜLU 1/2/3](https://github.com/allenai/open-instruct/blob/main/docs/tulu1_tulu2.md#benchmark-based-eval)
000027	* [Qwen2.5-Coder](https://qwenlm.github.io/blog/qwen2.5-coder-family/)
000028	* [CodeQwen 1.5](https://qwenlm.github.io/blog/codeqwen1.5/)
000029	* [DeepSeek-Coder V2](https://arxiv.org/pdf/2406.11931)
000030	* [Qwen2](https://arxiv.org/pdf/2407.10671)
000031	* [Snowflake Arctic](https://www.snowflake.com/en/data-cloud/arctic/)
000032	* [StarCoder2](https://arxiv.org/pdf/2402.19173)
000033	* [Magicoder](https://arxiv.org/pdf/2312.02120)
000034	* [WizardCoder](https://arxiv.org/pdf/2306.08568)
000035	
000036	Below tracks the notable updates of EvalPlus:
000037	
000038	- **[2024-10-20 `v0.3.1`]**: EvalPlus `v0.3.1` is officially released! Highlights: *(i)* Code efficiency evaluation via EvalPerf, *(ii)* one command to run all: generation + post-processing + evaluation, *(iii)* support for more inference backends such as Google Gemini & Anthropic, etc.
000039	- **[2024-06-09 pre `v0.3.0`]**: Improved ground-truth solutions for MBPP+ tasks (IDs: 459, 102, 559). Thanks to [EvalArena](https://github.com/crux-eval/eval-arena).
000040	- **[2024-04-17 pre `v0.3.0`]**: MBPP+ is upgraded to `v0.2.0` by removing some broken tasks (399 -> 378 tasks). ~4pp pass@1 improvement could be expected.
000041	
000042	<details><summary>Earlier news <i>:: click to expand ::</i></summary>
000043	<div>
000044	
000045	- ([`v0.2.1`](https://github.com/evalplus/evalplus/releases/tag/v0.2.1)) You can use EvalPlus datasets via [bigcode-evaluation-harness](https://github.com/bigcode-project/bigcode-evaluation-harness)! HumanEval+ oracle fixes (32).
000046	- ([`v0.2.0`](https://github.com/evalplus/evalplus/releases/tag/v0.2.0)) MBPP+ is released! HumanEval contract & input fixes (0/3/9/148/114/1/2/99/28/32/35/160).
000047	- ([`v0.1.7`](https://github.com/evalplus/evalplus/releases/tag/v0.1.7)) [Leaderboard](https://evalplus.github.io/leaderboard.html) release; HumanEval+ contract and input fixes (32/166/126/6)
000048	- ([`v0.1.6`](https://github.com/evalplus/evalplus/releases/tag/v0.1.6)) Configurable and by-default-conservative timeout settings; HumanEval+ contract & ground-truth fixes (129/148/75/53/0/3/9/140)
000049	- ([`v0.1.5`](https://github.com/evalplus/evalplus/releases/tag/v0.1.5)) HumanEval+ mini is released for ultra-fast evaluation when you have too many samples!
000050	- ([`v0.1.1`](https://github.com/evalplus/evalplus/releases/tag/v0.1.1)) Optimizing user experiences: evaluation speed, PyPI package, Docker, etc.
000051	- ([`v0.1.0`](https://github.com/evalplus/evalplus/releases/tag/v0.1.0)) HumanEval+ is released!
000052	
000053	</div>
000054	</details>
000055	
000056	
000057	## 📙 About
000058	
000059	EvalPlus is a rigorous evaluation framework for LLM4Code, with:
000060	
000061	- ✨ **HumanEval+**: 80x more tests than the original HumanEval!
000062	- ✨ **MBPP+**: 35x more tests than the original MBPP!
000063	- ✨ **EvalPerf**: evaluating the efficiency of LLM-generated code!
000064	- ✨ **Framework**: our packages/images/tools can easily and safely evaluate LLMs on above benchmarks.
000065	
000066	Why EvalPlus?
000067	
000068	- ✨ **Precise evaluation**: See [our leaderboard](https://evalplus.github.io/leaderboard.html) for latest LLM rankings before & after rigorous evaluation.
000069	- ✨ **Coding rigorousness**: Look at the score differences! esp. before & after using EvalPlus tests! Less drop means more rigorousness in code generation; while a bigger drop means the generated code tends to be fragile.
000070	- ✨ **Code efficiency**: Beyond correctness, our EvalPerf dataset evaluates the efficiency of LLM-generated code via performance-exercising coding tasks and test inputs.
000071	
000072	Want to know more details? Read our papers & materials!
000073	
000074	- **EvalPlus**: [NeurIPS'23 paper](https://openreview.net/forum?id=1qvx610Cu7), [Slides](https://docs.google.com/presentation/d/1eTxzUQG9uHaU13BGhrqm4wH5NmMZiM3nI0ezKlODxKs), [Poster](https://jw-liu.xyz/assets/pdf/EvalPlus_Poster.pdf), [Leaderboard](https://evalplus.github.io/leaderboard.html)
000075	- **EvalPerf**: [COLM'24 paper](https://openreview.net/forum?id=IBCBMeAhmC), [Poster](https://jw-liu.xyz/assets/pdf/jiawei-colm-evalperf-poster.pdf), [Documentation](./docs/evalperf.md), [Leaderboard](https://evalplus.github.io/evalperf.html)
000076	
000077	
000078	## 🔥 Quick Start
000079	
000080	### Code Correctness Evaluation: HumanEval(+) or MBPP(+)
000081	
000082	```bash
000083	pip install --upgrade "evalplus[vllm] @ git+https://github.com/evalplus/evalplus"
000084	# Or `pip install "evalplus[vllm]" --upgrade` for the latest stable release
000085	
000086	evalplus.evaluate --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000087	                  --dataset [humaneval|mbpp]             \
000088	                  --backend vllm                         \
000089	                  --greedy
000090	```
000091	
000092	<details><summary>🛡️ Safe code execution within Docker <i>:: click to expand ::</i></summary>
000093	<div>
000094	
000095	```bash
000096	# Local generation
000097	evalplus.codegen --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000098	                 --dataset humaneval                    \
000099	                 --backend vllm                         \
000100	                 --greedy
000101	
000102	# Code execution within Docker
000103	docker run --rm --pull=always -v $(pwd)/evalplus_results:/app ganler/evalplus:latest \
000104	           evalplus.evaluate --dataset humaneval                                     \
000105	           --samples /app/humaneval/ise-uiuc--Magicoder-S-DS-6.7B_vllm_temp_0.0.jsonl
000106	```
000107	
000108	</div>
000109	</details>
000110	
000111	### Code Efficiency Evaluation: EvalPerf (*nix only)
000112	
000113	```bash
000114	pip install --upgrade "evalplus[perf,vllm] @ git+https://github.com/evalplus/evalplus"
000115	# Or `pip install "evalplus[perf,vllm]" --upgrade` for the latest stable release
000116	
000117	sudo sh -c 'echo 0 > /proc/sys/kernel/perf_event_paranoid' # Enable perf
000118	evalplus.evalperf --model "ise-uiuc/Magicoder-S-DS-6.7B" --backend vllm
000119	```
000120	
000121	<details><summary>🛡️ Safe code execution within Docker <i>:: click to expand ::</i></summary>
000122	<div>
000123	
000124	```bash
000125	# Local generation
000126	evalplus.codegen --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000127	                 --dataset evalperf                     \
000128	                 --backend vllm                         \
000129	                 --temperature 1.0                      \
000130	                 --n-samples 100
000131	
000132	# Code execution within Docker
000133	sudo sh -c 'echo 0 > /proc/sys/kernel/perf_event_paranoid' # Enable perf
000134	docker run --cap-add PERFMON --rm --pull=always -v $(pwd)/evalplus_results:/app ganler/evalplus:latest \
000135	           evalplus.evalperf --samples /app/evalperf/ise-uiuc--Magicoder-S-DS-6.7B_vllm_temp_1.0.jsonl
000136	```
000137	
000138	</div>
000139	</details>
000140	
000141	## 🚀 LLM Backends
000142	
000143	### HuggingFace models
000144	
000145	- `transformers` backend:
000146	
000147	```bash
000148	evalplus.evaluate --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000149	                  --dataset [humaneval|mbpp]             \
000150	                  --backend hf                           \
000151	                  --greedy
000152	```
000153	
000154	> [!Note]
000155	>
000156	> EvalPlus uses different prompts for base and chat models.
000157	> By default it is detected by `tokenizer.chat_template` when using `hf`/`vllm` as backend.
000158	> For other backends, only chat mode is allowed.
000159	>
000160	> Therefore, if your base models come with a `tokenizer.chat_template`,
000161	> please add `--force-base-prompt` to avoid being evaluated
000162	> in a chat mode.
000163	
000164	<details><summary>Enable Flash Attention 2 <i>:: click to expand ::</i></summary>
000165	<div>
000166	
000167	```bash
000168	# Install Flash Attention 2
000169	pip install packaging ninja
000170	pip install flash-attn --no-build-isolation
000171	# Note: if you have installation problem, consider using pre-built
000172	# wheels from https://github.com/Dao-AILab/flash-attention/releases
000173	
000174	# Run evaluation with FA2
000175	evalplus.evaluate --model "ise-uiuc/Magicoder-S-DS-6.7B"         \
000176	                  --dataset [humaneval|mbpp]                     \
000177	                  --backend hf                                   \
000178	                  --attn-implementation [flash_attention_2|sdpa] \
000179	                  --greedy
000180	```
000181	
000182	</div>
000183	</details>
000184	
000185	- `vllm` backend:
000186	
000187	```bash
000188	evalplus.evaluate --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000189	                  --dataset [humaneval|mbpp]             \
000190	                  --backend vllm                         \
000191	                  --tp [TENSOR_PARALLEL_SIZE]            \
000192	                  --greedy
000193	```
000194	
000195	- `openai` compatible servers (e.g., [vLLM](https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html)):
000196	
000197	```bash
000198	# OpenAI models
000199	export OPENAI_API_KEY="{KEY}" # https://platform.openai.com/settings/organization/api-keys
000200	evalplus.evaluate --model "gpt-4o-2024-08-06"  \
000201	                  --dataset [humaneval|mbpp]   \
000202	                  --backend openai --greedy
000203	
000204	# DeepSeek
000205	export OPENAI_API_KEY="{KEY}" # https://platform.deepseek.com/api_keys
000206	evalplus.evaluate --model "deepseek-chat"              \
000207	                  --dataset [humaneval|mbpp]           \
000208	                  --base-url https://api.deepseek.com  \
000209	                  --backend openai --greedy
000210	
000211	# Grok
000212	export OPENAI_API_KEY="{KEY}" # https://console.x.ai/
000213	evalplus.evaluate --model "grok-beta"             \
000214	                  --dataset [humaneval|mbpp]      \
000215	                  --base-url https://api.x.ai/v1  \
000216	                  --backend openai --greedy
000217	
000218	# vLLM server
000219	# First, launch a vLLM server: https://docs.vllm.ai/en/latest/serving/deploying_with_docker.html
000220	evalplus.evaluate --model "ise-uiuc/Magicoder-S-DS-6.7B" \
000221	                  --dataset [humaneval|mbpp]             \
000222	                  --base-url http://localhost:8000/v1    \
000223	                  --backend openai --greedy
000224	
000225	# GPTQModel
000226	evalplus.evaluate --model "ModelCloud/Llama-3.2-1B-Instruct-gptqmodel-4bit-vortex-v1" \
000227	                  --dataset [humaneval|mbpp]                                          \
000228	                  --backend gptqmodel --greedy
000229	```
000230	
000231	### OpenAI models
000232	
000233	- Access OpenAI APIs from [OpenAI Console](https://platform.openai.com/)
000234	
000235	```bash
000236	export OPENAI_API_KEY="[YOUR_API_KEY]"
000237	evalplus.evaluate --model "gpt-4o"            \
000238	                  --dataset [humaneval|mbpp]  \
000239	                  --backend openai            \
000240	                  --greedy
000241	```
000242	
000243	### Anthropic models
000244	
000245	- Access Anthropic APIs from [Anthropic Console](https://console.anthropic.com/)
000246	
000247	```bash
000248	export ANTHROPIC_API_KEY="[YOUR_API_KEY]"
000249	evalplus.evaluate --model "claude-3-haiku-20240307" \
000250	                  --dataset [humaneval|mbpp]        \
000251	                  --backend anthropic               \
000252	                  --greedy
000253	```
000254	
000255	### Google Gemini models
000256	
000257	- Access Gemini APIs from [Google AI Studio](https://aistudio.google.com/)
000258	
000259	```bash
000260	export GOOGLE_API_KEY="[YOUR_API_KEY]"
000261	evalplus.evaluate --model "gemini-1.5-pro"    \
000262	                  --dataset [humaneval|mbpp]  \
000263	                  --backend google            \
000264	                  --greedy
000265	```
000266	
000267	### Amazon Bedrock models
000268	
000269	- [Amazon Bedrock](https://aws.amazon.com/bedrock/)
000270	
000271	```bash
000272	export BEDROCK_ROLE_ARN="[BEDROCK_ROLE_ARN]"
000273	evalplus.evaluate --model "anthropic.claude-3-5-sonnet-20241022-v2:0" \
000274	                  --dataset [humaneval|mbpp]                          \
000275	                  --backend bedrock                                   \
000276	                  --greedy
000277	```
000278	### Ollama backend
000279	
000280	- [Ollama](https://ollama.com/)
000281	
000282	```bash
000283	evalplus.evaluate --model "mistral:7b" \
000284	                  --dataset [humaneval|mbpp]          \
000285	                  --backend ollama                    \
000286	                  --base-url http://localhost:11434/v1 \
000287	                  --greedy
000288	```
000289	
000290	### Intel® Gaudi® Accelerator
000291	
000292	- [Intel® Gaudi®](https://docs.habana.ai/en/latest/index.html)
000293	
000294	To run `hf` backend for Intel Gaudi install [optimum-habana](https://github.com/huggingface/optimum-habana) first.
000295	
000296	```bash
000297	pip install git+https://github.com/huggingface/optimum-habana.git
000298	evalplus.evaluate --model "qwen/CodeQwen1.5-7B-Chat" \
000299	                  --dataset [humaneval|mbpp]         \
000300	                  --backend hf_gaudi                 \
000301	                  --greedy                           \
000302	                  --torch_compile
000303	```
000304	OR in Lazy Mode:
000305	```bash
000306	PT_HPU_LAZY_MODE=1 evalplus.evaluate --model "qwen/CodeQwen1.5-7B-Chat" \
000307	                  --dataset [humaneval|mbpp]                            \
000308	                  --backend hf_gaudi                                    \
000309	                  --greedy
000310	```
000311	
000312	To run `vllm` backend for Intel Gaudi install [HabanaAI vllm](https://github.com/HabanaAI/vllm-fork) first.
000313	
000314	```bash
000315	git clone https://github.com/HabanaAI/vllm-fork.git
000316	cd vllm-fork
000317	git checkout habana_main
000318	pip install --upgrade pip
000319	pip install -r requirements-hpu.txt
000320	python setup.py develop
000321	```
000322	Then run:
000323	```bash
000324	PT_HPU_LAZY_MODE=1 evalplus.evaluate --model "qwen/CodeQwen1.5-7B-Chat" \
000325	                  --dataset [humaneval|mbpp]                            \
000326	                  --backend vllm                                        \
000327	                  --greedy
000328	```
000329	You can checkout the generation and results at `evalplus_results/[humaneval|mbpp]/`
000330	
000331	<details><summary>⏬ Using EvalPlus as a local repo? <i>:: click to expand ::</i></summary>
000332	<div>
000333	
000334	```bash
000335	git clone https://github.com/evalplus/evalplus.git
000336	cd evalplus
000337	export PYTHONPATH=$PYTHONPATH:$(pwd)
000338	pip install -r requirements.txt
000339	```
000340	
000341	</div>
000342	</details>
000343	
000344	## 📚 Documents
000345	
000346	To learn more about how to use EvalPlus, please refer to:
000347	
000348	- [EvalPlus Commands](./docs/cli.md)
000349	- [EvalPerf](./docs/evalperf.md)
000350	- [Program Execution](./docs/execution.md)
000351	
000352	## 📜 Citation
000353	
000354	```bibtex
000355	@inproceedings{evalplus,
000356	  title = {Is Your Code Generated by Chat{GPT} Really Correct? Rigorous Evaluation of Large Language Models for Code Generation},
000357	  author = {Liu, Jiawei and Xia, Chunqiu Steven and Wang, Yuyao and Zhang, Lingming},
000358	  booktitle = {Thirty-seventh Conference on Neural Information Processing Systems},
000359	  year = {2023},
000360	  url = {https://openreview.net/forum?id=1qvx610Cu7},
000361	}
000362	
000363	@inproceedings{evalperf,
000364	  title = {Evaluating Language Models for Efficient Code Generation},
000365	  author = {Liu, Jiawei and Xie, Songrun and Wang, Junhao and Wei, Yuxiang and Ding, Yifeng and Zhang, Lingming},
000366	  booktitle = {First Conference on Language Modeling},
000367	  year = {2024},
000368	  url = {https://openreview.net/forum?id=IBCBMeAhmC},
000369	}
000370	```
000371	
000372	## 🙏 Acknowledgement
000373	
000374	- [HumanEval](https://github.com/openai/human-eval)
000375	- [MBPP](https://github.com/google-research/google-research/tree/master/mbpp)
