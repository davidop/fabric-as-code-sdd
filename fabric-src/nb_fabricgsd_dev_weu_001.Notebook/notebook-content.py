# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "8cfbf1bb-b082-b20b-45a7-a9b8661b6c11",
# META       "default_lakehouse_name": "lakehouse_fabricgsd_dev_001",
# META       "default_lakehouse_workspace_id": "00000000-0000-0000-0000-000000000000"
# META     }
# META   }
# META }

# MARKDOWN ********************

# # Ventas de Contoso: de CSV a capa gold
#
# Implementa RF-02, RF-03, RF-04 y RNF-06 de `specs/001-ventas-contoso/spec.md`.

# CELL ********************

from pyspark.sql import functions as F

# fabric-cicd sustituye este valor al publicar (ver fabric-src/parameter.yml).
ENVIRONMENT = "dev"
SOURCE_PATH = "Files/raw/sales.csv"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# RF-02: ingesta del CSV
schema = (
    "OrderId INT, OrderDate DATE, CustomerId STRING, Product STRING, "
    "Region STRING, Quantity INT, UnitPrice DOUBLE"
)
raw_sales = spark.read.option("header", True).schema(schema).csv(SOURCE_PATH)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# RF-03: capa silver con ingresos, coste y margen
# Costes estimados para la demo. En un caso real vendrían del ERP.
product_costs = spark.createDataFrame(
    [
        ("Laptop", 500.0),
        ("Monitor", 100.0),
        ("Keyboard", 20.0),
        ("Mouse", 12.0),
        ("Docking Station", 80.0),
    ],
    "Product STRING, CostPrice DOUBLE",
)

silver_sales = (
    raw_sales.join(product_costs, "Product", "left")
    .withColumn("Revenue", F.col("Quantity") * F.col("UnitPrice"))
    .withColumn("Cost", F.col("Quantity") * F.col("CostPrice"))
    .withColumn("Margin", F.col("Revenue") - F.col("Cost"))
    .withColumn(
        "MarginPercentage",
        F.when(F.col("Revenue") == 0, F.lit(0.0)).otherwise(
            F.round(F.col("Margin") / F.col("Revenue") * 100, 2)
        ),
    )
    .withColumn("Environment", F.lit(ENVIRONMENT))
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# RF-04: capa gold agregada por región, producto y fecha
gold_sales_metrics = (
    silver_sales.groupBy("Region", "Product", "OrderDate")
    .agg(
        F.sum("Quantity").alias("TotalQuantity"),
        F.sum("Revenue").alias("TotalRevenue"),
        F.sum("Cost").alias("TotalCost"),
        F.sum("Margin").alias("TotalMargin"),
    )
    .withColumn(
        "AvgMarginPercentage",
        F.when(F.col("TotalRevenue") == 0, F.lit(0.0)).otherwise(
            F.round(F.col("TotalMargin") / F.col("TotalRevenue") * 100, 2)
        ),
    )
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# RNF-06: capa gold con las ventas por región
gold_region_sales = (
    silver_sales.groupBy("Region")
    .agg(
        F.sum("Quantity").alias("TotalQuantity"),
        F.sum("Revenue").alias("TotalRevenue"),
        F.sum("Cost").alias("TotalCost"),
        F.sum("Margin").alias("TotalMargin"),
    )
    .withColumn(
        "MarginPercentage",
        F.when(F.col("TotalRevenue") == 0, F.lit(0.0)).otherwise(
            F.round(F.col("TotalMargin") / F.col("TotalRevenue") * 100, 2)
        ),
    )
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Criterios de aceptación: si fallan, el smoke test del despliegue falla.
raw_rows = raw_sales.count()
silver_rows = silver_sales.count()
assert raw_rows > 0, f"{SOURCE_PATH} no contiene ventas"
assert silver_rows == raw_rows, f"RF-02: {silver_rows} filas en silver y {raw_rows} en origen"

missing_cost = [r["Product"] for r in silver_sales.filter("CostPrice IS NULL").select("Product").distinct().collect()]
assert not missing_cost, f"RF-03: productos sin coste conocido: {missing_cost}"

region_rows = gold_region_sales.count()
silver_regions = silver_sales.select("Region").distinct().count()
assert region_rows == silver_regions, f"RNF-06: {region_rows} filas en gold_region_sales y {silver_regions} regiones en silver"

silver_revenue = silver_sales.agg(F.sum("Revenue")).first()[0] or 0.0
region_revenue = gold_region_sales.agg(F.sum("TotalRevenue")).first()[0] or 0.0
assert abs(region_revenue - silver_revenue) < 0.01, f"RNF-06: ingresos por región {region_revenue} y en silver {silver_revenue}"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

silver_sales.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("dbo.silver_sales")
gold_sales_metrics.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("dbo.gold_sales_metrics")
gold_region_sales.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("dbo.gold_region_sales")

print(f"[{ENVIRONMENT}] silver: {silver_rows} filas, gold: {gold_sales_metrics.count()} filas, gold por región: {region_rows} filas")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
