import pandas as pd
from langchain_core.tools import tool

@tool
def calculate_dataframe(data: list, operation: str, groupby: str = None, column: str = "amount"):
    """
    Perform calculations on transaction data using pandas DataFrame.
    - data: list of dicts (transactions)
    - operation: "sum", "mean", etc.
    - groupby: column to group by (e.g., "year")
    - column: column to operate on (default "amount")
    """
    df = pd.DataFrame(data)
    if groupby:
        result = df.groupby(groupby)[column].agg(operation).to_dict()
    else:
        result = getattr(df[column], operation)()
    return {"result": result}
