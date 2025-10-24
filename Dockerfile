FROM harbor.svite.com/library/python:3.12.9
WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt

RUN pip install --no-cache-dir --upgrade -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

WORKDIR /workspace

COPY entrypoint.sh /
RUN chmod +x /entrypoint.sh
COPY app /workspace/app
COPY grpc /workspace/grpc

ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
