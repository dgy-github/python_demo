from snowflake import SnowflakeGenerator

snow_id_gen = SnowflakeGenerator(42)


def next_id() -> str:
    return str(next(snow_id_gen))
