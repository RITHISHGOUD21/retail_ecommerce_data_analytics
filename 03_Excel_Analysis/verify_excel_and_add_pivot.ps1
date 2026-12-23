$ErrorActionPreference = "Stop"
$xlsxPath = "C:\Users\B RITISH GOUD\.gemini\antigravity\scratch\Retail_Ecommerce_Data_Analytics\03_Excel_Analysis\Retail_Ecommerce_Sales_Analysis.xlsx"

$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false

try {
    $wb = $excel.Workbooks.Open($xlsxPath)

    # Add a native Excel PivotTable sheet from Order_Level_Data
    $existingPivot = $wb.Worksheets | Where-Object { $_.Name -eq "Native_Pivot_Analysis" }
    if ($existingPivot) { $existingPivot.Delete() }

    $wsOrd = $wb.Worksheets.Item("Order_Level_Data")
    $lastRow = $wsOrd.UsedRange.Rows.Count
    $srcRange = $wsOrd.Range("A1:M$lastRow")

    $wsPivot = $wb.Worksheets.Add($wb.Worksheets.Item("Customer_RFM_Summary"))
    $wsPivot.Name = "Native_Pivot_Analysis"

    $pivotCache = $wb.PivotCaches().Create(1, $srcRange) # 1 = xlDatabase
    $pivotTable = $pivotCache.CreatePivotTable($wsPivot.Range("A3"), "SalesRegionPivot")

    # Configure Pivot Rows, Columns, Values
    $fYearMonth = $pivotTable.PivotFields("YearMonth")
    $fYearMonth.Orientation = 1 # xlRowField
    $fRegion = $pivotTable.PivotFields("Region")
    $fRegion.Orientation = 2 # xlColumnField

    $fRev = $pivotTable.AddDataField($pivotTable.PivotFields("OrderRevenue"), "Sum of OrderRevenue (£)", -4157) # xlSum
    $fRev.NumberFormat = "£#,##0.00"

    $wsPivot.Range("A1").Value2 = "NATIVE EXCEL PIVOT TABLE: MONTHLY REVENUE BY REGION"
    $wsPivot.Range("A1").Font.Bold = $true
    $wsPivot.Range("A1").Font.Size = 14

    # Add a PivotChart linked to the PivotTable
    $chartObj = $wsPivot.ChartObjects().Add(480, 40, 520, 320)
    $chart = $chartObj.Chart
    $chart.SetSourceData($pivotTable.TableRange1)
    $chart.ChartType = 51 # xlColumnClustered
    $chart.HasTitle = $true
    $chart.ChartTitle.Text = "Regional Revenue by Month (PivotChart)"

    # Full recalculation
    $excel.CalculateFullRebuild()

    # Check formula errors across key summary sheets + sample rows of data sheets
    $sheetsToCheck = @("Executive_Dashboard", "Monthly_Trend", "Category_Country_Analysis", "Product_Lookup_Tool")
    $errorCount = 0
    foreach ($sName in $sheetsToCheck) {
        $ws = $wb.Worksheets.Item($sName)
        $used = $ws.UsedRange
        for ($r = 1; $r -le $used.Rows.Count; $r++) {
            for ($c = 1; $c -le $used.Columns.Count; $c++) {
                $cell = $ws.Cells.Item($r, $c)
                $txt = [string]$cell.Text
                if ($txt -match "^#(NAME\?|VALUE!|REF!|DIV/0!|N/A|NUM!|NULL!)$") {
                    Write-Output "ERROR in $sName R${r}C${c}: $txt (Formula: $($cell.Formula))"
                    $errorCount++
                }
            }
        }
    }

    # Spot-check top 50 rows of large formula sheets
    foreach ($sName in @("Customer_RFM_Summary", "Product_Master", "Order_Level_Data")) {
        $ws = $wb.Worksheets.Item($sName)
        $maxC = $ws.UsedRange.Columns.Count
        for ($r = 2; $r -le 50; $r++) {
            for ($c = 1; $c -le $maxC; $c++) {
                $cell = $ws.Cells.Item($r, $c)
                $txt = [string]$cell.Text
                if ($txt -match "^#(NAME\?|VALUE!|REF!|DIV/0!|N/A|NUM!|NULL!)$") {
                    Write-Output "ERROR in $sName R${r}C${c}: $txt"
                    $errorCount++
                }
            }
        }
    }

    $wsDash = $wb.Worksheets.Item("Executive_Dashboard")
    Write-Output "Verified Total Revenue (B5): $($wsDash.Range('A5').Text)"
    Write-Output "Verified Total Orders (D5): $($wsDash.Range('C5').Text)"
    Write-Output "Verified AOV (F5): $($wsDash.Range('E5').Text)"
    Write-Output "Verified Total Units (H5): $($wsDash.Range('G5').Text)"
    Write-Output "Verified Registered Customers (J5): $($wsDash.Range('I5').Text)"

    $wsLookup = $wb.Worksheets.Item("Product_Lookup_Tool")
    Write-Output "Lookup B7 (XLOOKUP Desc): $($wsLookup.Range('B7').Text)"
    Write-Output "Lookup B8 (INDEX/MATCH Cat): $($wsLookup.Range('B8').Text)"
    Write-Output "Lookup B10 (INDEX/MATCH Rev): $($wsLookup.Range('B10').Text)"
    Write-Output "Total Formula Errors Found: $errorCount"

    $wb.Save()
    $wb.Close($true)
}
finally {
    $excel.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel) | Out-Null
}
