// Power Query (M) to load both DCs' weekly files from a SharePoint or local folder into one table.
// Same rules as otd/ingest.py: DC02 Excel with a title block, DC05 CSV with codes.
// Parameter: FolderPath (text), e.g. "C:\\OTD\\raw" or a SharePoint folder via SharePoint.Files.
let
    Source = Folder.Files(FolderPath),

    // DC02: Excel, header on row 4, footer rows dropped by keeping store ids only
    DC02Files = Table.SelectRows(Source, each Text.StartsWith([Name], "DC02_service_") and [Extension] = ".xlsx"),
    DC02Parsed = Table.AddColumn(DC02Files, "Data", each
        let
            Sheet = Excel.Workbook([Content], null, true){[Item = "Service Report", Kind = "Sheet"]}[Data],
            Skipped = Table.Skip(Sheet, 3),
            Promoted = Table.PromoteHeaders(Skipped, [PromoteAllScalars = true]),
            Stores = Table.SelectRows(Promoted, each [#"Store #"] <> null and Text.StartsWith(Text.From([#"Store #"]), "S")),
            WeekStart = Date.FromText(Text.Middle([Name], 13, 8), [Format = "yyyyMMdd"]),
            Shaped = Table.TransformColumns(Stores, {
                {"Sched Arrival", each DateTime.From(_), type datetime},
                {"Actual Arrival", each if _ = "NO DELIVERY" then null else DateTime.From(_), type nullable datetime}}),
            Out = Table.FromRecords(List.Transform(Table.ToRecords(Shaped), (r) => [
                dc_code = "DC02", week_start = WeekStart, store_id = Text.From(r[#"Store #"]),
                route = Text.From(r[Route]), stop_seq = Number.From(r[Stop]),
                window_start = r[#"Sched Arrival"],
                window_end = r[#"Sched Arrival"] + #duration(0, Number.From(r[#"Window (hrs)"]), 0, 0),
                arrived = r[#"Actual Arrival"],
                reason = if r[#"Late Reason"] = null then "" else r[#"Late Reason"]]))
        in Out),

    // DC05: CSV, separate date and time columns, short reason codes
    Codes = [TRF = "Traffic", DSP = "Late dispatch", LDG = "Loading delay", WX = "Weather",
             HOS = "Driver hours", PSD = "Prior stop delay", CLS = "Store closed"],
    DC05Files = Table.SelectRows(Source, each Text.StartsWith([Name], "dc05_otd_") and [Extension] = ".csv"),
    DC05Parsed = Table.AddColumn(DC05Files, "Data", each
        let
            Csv = Table.PromoteHeaders(Csv.Document([Content], [Delimiter = ",", Encoding = 65001])),
            WeekStart = Date.FromText(Text.Middle([Name], 9, 10)),
            Out = Table.FromRecords(List.Transform(Table.ToRecords(Csv), (r) => [
                dc_code = "DC05", week_start = WeekStart, store_id = r[store_id], route = r[route_no],
                stop_seq = Number.From(r[stop]),
                window_start = DateTime.FromText(r[window_date] & " " & r[window_from]),
                window_end = DateTime.FromText(r[window_date] & " " & r[window_to]),
                arrived = if r[arrival_date] = "" then null else DateTime.FromText(r[arrival_date] & " " & r[arrival_time]),
                reason = if r[exception_code] = "" then "" else Record.FieldOrDefault(Codes, r[exception_code], r[exception_code])]))
        in Out),

    Combined = Table.Combine(DC02Parsed[Data] & DC05Parsed[Data]),
    Typed = Table.TransformColumnTypes(Combined, {
        {"week_start", type date}, {"stop_seq", Int64.Type}, {"window_start", type datetime},
        {"window_end", type datetime}, {"arrived", type nullable datetime}}),

    // status: same rule as Python and SQL (30 minutes early grace, late after the window ends)
    WithStatus = Table.AddColumn(Typed, "status", each
        if [arrived] = null then "Missed"
        else if [arrived] < [window_start] - #duration(0, 0, 30, 0) then "Early"
        else if [arrived] > [window_end] then "Late"
        else "On time", type text),
    WithFlag = Table.AddColumn(WithStatus, "on_time", each if [status] = "On time" then 1 else 0, Int64.Type)
in
    WithFlag
