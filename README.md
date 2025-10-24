# 思维特面料识别

## 项目初始化

```shell

uv sync
```

## 代码检测

### ruff 修复
```shell

uv run ruff check . --fix
```

## 数据库版本管理(alembic)

### 初始化
```shell

uv run alembic init app/alembic
```

### 自动生成升降级脚本

```shell
uv run alembic revision --autogenerate -m "init database tables"

```

### 执行数据库升级

```shell

uv run alembic upgrade head
```

### 执行数据库降级

```shell

uv run alembic downgrade base
```
或者
```shell

uv run alembic downgrade 04bc1f1c9a52
```
## 镜像构建

### 导出依赖
```shell

uv pip freeze > requirements.txt
```

### 使用国内镜像安装依赖
```shell

pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

## GRPC代码生成

进入到需要生成代码的目录

```shell
python -m grpc_tools.protoc -I../protos --python_out=. --pyi_out=. --grpc_python_out=. ../protos/account.proto
python -m grpc_tools.protoc -I../protos --python_out=. --pyi_out=. --grpc_python_out=. ../protos/model_provider.proto

python -m grpc_tools.protoc -I../protos --python_out=. --pyi_out=. --grpc_python_out=. ../protos/rag.proto
```