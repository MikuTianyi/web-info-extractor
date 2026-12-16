# Web Info Extractor

提取单个网页的标题和 HTTP(S) 链接。按首次出现顺序去重，使用重定向后的页面地址解析相对链接。

安装 uv 后，在仓库根目录执行

```sh
uv sync --locked
uv run web-info-extractor https://example.com/
```

输出依次为标题、链接数量和链接列表。无标题时标题留空，无链接时数量为 0。请求超时设为 10 秒，请求失败时打印错误并以状态码 1 退出。
