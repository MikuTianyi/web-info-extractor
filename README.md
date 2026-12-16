# Web Info Extractor

提取单个网页的标题和 HTTP(S) 链接。按首次出现顺序去重，使用重定向后的页面地址解析相对链接。

安装 uv 后，在仓库根目录执行

```sh
uv sync --locked
uv run web-info-extractor https://example.com/
```

输出依次为标题、链接数量和链接列表。无标题时标题留空，无链接时数量为 0。请求超时设为 10 秒，请求失败时打印错误并以状态码 1 退出。

## 构建软件包

在仓库根目录执行 `uv build`。构建完成后，`dist/` 中的 `.whl` 可用于安装，`.tar.gz` 包含源码。

## 在 Docker 中运行测试

```sh
docker build -t web-info-extractor:0.1.0 .
docker run --rm --network none web-info-extractor:0.1.0
```

构建时需要联网下载依赖。容器启动后默认执行 `pytest -q`，测试可离线运行。使用 Docker Compose 时，可以直接执行 `docker compose up --build --exit-code-from tests`，命令会返回测试容器的退出码。

## 持续集成

推送代码或向 `main` 提交 PR 时，[CI](https://github.com/MikuTianyi/web-info-extractor/actions/workflows/ci.yml) 会运行 pytest、Ruff 代码检查和格式检查。检查通过后，Python 打包和 Docker 镜像构建并行执行，镜像构建完成后还会离线运行测试。

登录 GitHub，打开一次成功运行的摘要，在 Artifacts 中下载 `web-info-extractor-dist`，解压后可得到 Wheel 和源码包。
