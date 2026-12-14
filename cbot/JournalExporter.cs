// JournalExporter — cTrader cBot for the SFP Journal.
// After every New York close (default 17:05 ET) it saves, for each symbol:
//   <Folder>/<NAME>_5m_UTC.csv   (last 14 days of 5-minute bars, for the Execution tab's 5m chart)
//   <Folder>/<NAME>_15m_UTC.csv  (last 14 days of 15-minute bars: this week and last week)
//   <Folder>/<NAME>_1H_UTC.csv   (last 14 days of 1-hour bars)
//   <Folder>/<NAME>_D1_UTC.csv   (about 3 years of daily bars, for the weekly/daily bias and monthly charts)
// and <Folder>/trades.csv (every closed trade in the account history), then writes <Folder>/feed_done.txt.
// It also exports when started. If the Mac was asleep or offline at the close, it exports as soon as cTrader is back
// and connected with fresh prices (checked every minute). Times are UTC; the Mac updater converts them to New York time.
// Live feed (11 Dec 2026): every second it also writes <LiveFolder>/live.json (bid, ask, New York time and the
// running 5m and 15m candle per symbol), and every minute <LiveFolder>/live_bars.json (the last 24 hours of 5m and
// 15m candles, New York time) so the journal's Execution chart can fill the gap since the last export.
// Both are written to a temp file and then renamed, so the journal never reads a half-written file.
// They live in ~/TradingCharts/live (not data_live, so the market scanner's reload check is not set off every second).
// Attach it to any one chart and leave cTrader running.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using cAlgo.API;

namespace cAlgo.Robots
{
    [Robot(AccessRights = AccessRights.FullAccess, TimeZone = TimeZones.UTC)]
    public class JournalExporter : Robot
    {
        [Parameter("Journal name = cTrader symbol, comma separated",
            DefaultValue = "EURUSD=EURUSD,GBPUSD=GBPUSD,USDJPY=USDJPY,AUDUSD=AUDUSD,USDCHF=USDCHF,NZDUSD=NZDUSD,USDCAD=USDCAD,XAUUSD=XAUUSD,USOIL=SpotCrude,US100=NAS100,US500=US500,US30=US30,DXY=USDX")]
        public string SymbolMap { get; set; }

        [Parameter("Export folder (blank = ~/TradingCharts/feed)", DefaultValue = "")]
        public string Folder { get; set; }

        [Parameter("Export time, New York hour", DefaultValue = 17, MinValue = 0, MaxValue = 23)]
        public int ExportHour { get; set; }

        [Parameter("Export time, minute", DefaultValue = 5, MinValue = 0, MaxValue = 59)]
        public int ExportMinute { get; set; }

        [Parameter("5m history, days", DefaultValue = 14, MinValue = 3)]
        public int Days5 { get; set; }

        [Parameter("15m history, days", DefaultValue = 14, MinValue = 7)]
        public int Days15 { get; set; }

        [Parameter("1H history, days", DefaultValue = 14, MinValue = 7)]
        public int Days1H { get; set; }

        [Parameter("Daily history, days (weekly, daily and monthly charts)", DefaultValue = 1150, MinValue = 400)]
        public int DaysD1 { get; set; }

        [Parameter("Live feed folder (blank = ~/TradingCharts/live)", DefaultValue = "")]
        public string LiveFolder { get; set; }

        [Parameter("Live feed on", DefaultValue = true)]
        public bool LiveOn { get; set; }

        // journal name -> chart file code, the same names as the files in data_live (daily_update.py CODE)
        private static readonly Dictionary<string, string> Code = new Dictionary<string, string>
            { { "US100", "NQ" }, { "US500", "ES" }, { "US30", "YM" }, { "XAUUSD", "GC" }, { "USOIL", "CL" } };

        private TimeZoneInfo _ny;
        private string _liveDir;
        private int _ticks;                                   // seconds since the last export check
        private DateTime _lastBarsUtc = DateTime.MinValue;    // last live_bars.json write
        private readonly List<LiveSym> _live = new List<LiveSym>();
        private class LiveSym { public string Code; public string Name; public Bars M5; public Bars M15; }
        private DateTime _lastExportNy = DateTime.MinValue;   // New York time of the last export
        private string _dir;

        protected override void OnStart()
        {
            _ny = FindNewYork();
            _dir = string.IsNullOrWhiteSpace(Folder)
                ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "TradingCharts", "feed")
                : Folder.Trim();
            Directory.CreateDirectory(_dir);
            Print("Exporting to {0}", _dir);
            CheckSymbols();
            var ny = TimeZoneInfo.ConvertTimeFromUtc(Server.Time, _ny);
            if (FreshPrices(LastClose(ny))) ExportAll();          // otherwise the timer exports once prices are in
            _liveDir = string.IsNullOrWhiteSpace(LiveFolder)
                ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "TradingCharts", "live")
                : LiveFolder.Trim();
            if (LiveOn) StartLive();
            Timer.Start(TimeSpan.FromSeconds(1));
        }

        protected override void OnTimer()
        {
            if (LiveOn) WriteLive();
            if (++_ticks < 60) return;                              // the export check still runs once a minute
            _ticks = 0;
            var ny = TimeZoneInfo.ConvertTimeFromUtc(Server.Time, _ny);
            var close = LastClose(ny);
            if (_lastExportNy >= close) return;                     // already exported after the latest close
            if (!FreshPrices(close)) return;                       // just woke up / reconnecting: try again next minute
            ExportAll();
        }

        // Latest weekday New York close (Mon-Fri, at the export time) at or before 'ny'.
        private DateTime LastClose(DateTime ny)
        {
            var c = ny.Date.AddHours(ExportHour).AddMinutes(ExportMinute);
            if (ny < c) c = c.AddDays(-1);
            while (c.DayOfWeek == DayOfWeek.Saturday || c.DayOfWeek == DayOfWeek.Sunday) c = c.AddDays(-1);
            return c;
        }

        // True once the first symbol's 15m bars reach the close (prices have caught up after a wake or reconnect).
        private bool FreshPrices(DateTime closeNy)
        {
            try
            {
                var first = ParseMap().Values.FirstOrDefault(Symbols.Exists);
                if (first == null) return true;
                var bars = MarketData.GetBars(TimeFrame.Minute15, first);
                if (bars.Count == 0) return false;
                var lastNy = TimeZoneInfo.ConvertTimeFromUtc(bars.OpenTimes.LastValue, _ny);
                if (lastNy >= closeNy.AddMinutes(-ExportMinute - 45)) return true;
                Print("Waiting for fresh prices (last bar {0:ddd HH:mm} NY, close {1:ddd HH:mm} NY)", lastNy, closeNy);
                return false;
            }
            catch { return false; }
        }

        private void ExportAll()
        {
            var ny = TimeZoneInfo.ConvertTimeFromUtc(Server.Time, _ny);
            _lastExportNy = ny;
            int ok = 0;
            foreach (var kv in ParseMap())
            {
                try
                {
                    if (!Symbols.Exists(kv.Value)) { Print("Skipped {0}: symbol '{1}' not found", kv.Key, kv.Value); continue; }
                    WriteBars(kv.Key, kv.Value, TimeFrame.Minute5, Days5, "5m");
                    WriteBars(kv.Key, kv.Value, TimeFrame.Minute15, Days15, "15m");
                    WriteBars(kv.Key, kv.Value, TimeFrame.Hour, Days1H, "1H");
                    WriteBars(kv.Key, kv.Value, TimeFrame.Daily, DaysD1, "D1");
                    ok++;
                }
                catch (Exception e) { Print("Error on {0}: {1}", kv.Key, e.Message); }
            }
            try { WriteTrades(); } catch (Exception e) { Print("Trades export error: {0}", e.Message); }
            System.IO.File.WriteAllText(Path.Combine(_dir, "feed_done.txt"),
                Server.Time.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture) + " UTC, " + ok + " symbols\n");
            Print("Export done: {0} symbols, {1:yyyy-MM-dd HH:mm} New York", ok, ny);
        }

        private Dictionary<string, string> ParseMap()
        {
            var d = new Dictionary<string, string>();
            foreach (var part in SymbolMap.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var p = part.Split('=');
                if (p.Length == 2 && p[0].Trim() != "" && p[1].Trim() != "") d[p[0].Trim()] = p[1].Trim();
            }
            return d;
        }

        private void CheckSymbols()
        {
            foreach (var kv in ParseMap().Where(k => !Symbols.Exists(k.Value)))
            {
                var hints = Symbols.Where(s => s.IndexOf(kv.Key.Substring(0, Math.Min(3, kv.Key.Length)), StringComparison.OrdinalIgnoreCase) >= 0
                                            || s.IndexOf("NAS", StringComparison.OrdinalIgnoreCase) >= 0 && kv.Key == "US100"
                                            || s.IndexOf("CRUDE", StringComparison.OrdinalIgnoreCase) >= 0 && kv.Key == "USOIL"
                                            || s.IndexOf("WTI", StringComparison.OrdinalIgnoreCase) >= 0 && kv.Key == "USOIL"
                                            || (s.IndexOf("USDX", StringComparison.OrdinalIgnoreCase) >= 0 || s.IndexOf("DXY", StringComparison.OrdinalIgnoreCase) >= 0) && kv.Key == "DXY")
                                   .Take(8);
                Print("Symbol for {0} not found ('{1}'). Possible names: {2}", kv.Key, kv.Value, string.Join(", ", hints));
            }
        }

        private void WriteBars(string name, string symbol, TimeFrame tf, int days, string tag)
        {
            var bars = MarketData.GetBars(tf, symbol);
            var from = Server.Time.AddDays(-days);
            int guard = 0;
            while (bars.Count > 0 && bars.OpenTimes[0] > from && guard++ < 200)
                if (bars.LoadMoreHistory() == 0) break;
            var sb = new StringBuilder("time_utc,open,high,low,close,volume\n");
            for (int i = 0; i < bars.Count; i++)
            {
                if (bars.OpenTimes[i] < from) continue;
                sb.Append(bars.OpenTimes[i].ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture)).Append(',')
                  .Append(bars.OpenPrices[i].ToString(CultureInfo.InvariantCulture)).Append(',')
                  .Append(bars.HighPrices[i].ToString(CultureInfo.InvariantCulture)).Append(',')
                  .Append(bars.LowPrices[i].ToString(CultureInfo.InvariantCulture)).Append(',')
                  .Append(bars.ClosePrices[i].ToString(CultureInfo.InvariantCulture)).Append(',')
                  .Append(bars.TickVolumes[i].ToString(CultureInfo.InvariantCulture)).Append('\n');
            }
            var path = Path.Combine(_dir, name + "_" + tag + "_UTC.csv");
            System.IO.File.WriteAllText(path + ".tmp", sb.ToString());
            if (System.IO.File.Exists(path)) System.IO.File.Delete(path);
            System.IO.File.Move(path + ".tmp", path);
        }

        // ---------------- live feed ----------------
        private void StartLive()
        {
            try
            {
                Directory.CreateDirectory(_liveDir);
                foreach (var kv in ParseMap())
                {
                    if (!Symbols.Exists(kv.Value)) continue;
                    _live.Add(new LiveSym
                    {
                        Code = Code.ContainsKey(kv.Key) ? Code[kv.Key] : kv.Key,
                        Name = kv.Value,
                        M5 = MarketData.GetBars(TimeFrame.Minute5, kv.Value),
                        M15 = MarketData.GetBars(TimeFrame.Minute15, kv.Value)
                    });
                }
                Print("Live feed: {0} symbols to {1}", _live.Count, Path.Combine(_liveDir, "live.json"));
            }
            catch (Exception e) { Print("Live feed off: {0}", e.Message); LiveOn = false; }
        }

        private void WriteLive()
        {
            try
            {
                var inv = CultureInfo.InvariantCulture;
                var now = Server.Time;
                var sb = new StringBuilder("{\"_utc\":");
                sb.Append(((long)(now - new DateTime(1970, 1, 1)).TotalMilliseconds).ToString(inv))
                  .Append(",\"_t\":\"").Append(Et(now, "yyyy-MM-dd HH:mm:ss")).Append('"');
                foreach (var L in _live)
                {
                    if (L.M15.Count == 0) continue;
                    var sym = Symbols.GetSymbol(L.Name);
                    var d = sym.Digits;
                    sb.Append(",\"").Append(L.Code).Append("\":{\"bid\":").Append(Num(sym.Bid, d))
                      .Append(",\"ask\":").Append(Num(sym.Ask, d))
                      .Append(",\"t\":\"").Append(Et(now, "yyyy-MM-dd HH:mm:ss")).Append('"');
                    if (L.M5.Count > 0) sb.Append(",\"bar5\":").Append(Bar(L.M5, L.M5.Count - 1, d, true));
                    sb.Append(",\"bar15\":").Append(Bar(L.M15, L.M15.Count - 1, d, true)).Append('}');
                }
                sb.Append("}\n");
                Swap(Path.Combine(_liveDir, "live.json"), sb.ToString());
                if ((now - _lastBarsUtc).TotalSeconds >= 60) { _lastBarsUtc = now; WriteLiveBars(now); }
            }
            catch (Exception e) { Print("Live feed error: {0}", e.Message); }
        }

        // the last 24 hours of 5m and 15m candles, so the journal can fill the gap since the last export
        private void WriteLiveBars(DateTime now)
        {
            var from = now.AddHours(-24);
            var sb = new StringBuilder("{\"_utc\":");
            sb.Append(((long)(now - new DateTime(1970, 1, 1)).TotalMilliseconds).ToString(CultureInfo.InvariantCulture));
            foreach (var L in _live)
            {
                var d = Symbols.GetSymbol(L.Name).Digits;
                sb.Append(",\"").Append(L.Code).Append("\":{\"m5\":[").Append(Rows(L.M5, from, d))
                  .Append("],\"m15\":[").Append(Rows(L.M15, from, d)).Append("]}");
            }
            sb.Append("}\n");
            Swap(Path.Combine(_liveDir, "live_bars.json"), sb.ToString());
        }

        private string Rows(Bars b, DateTime fromUtc, int d)
        {
            var sb = new StringBuilder();
            for (int i = 0; i < b.Count; i++)
            {
                if (b.OpenTimes[i] < fromUtc) continue;
                if (sb.Length > 0) sb.Append(',');
                sb.Append(Bar(b, i, d, false));
            }
            return sb.ToString();
        }

        // one candle: {"t","o","h","l","c"} (object) or ["t",o,h,l,c] (row); t = New York wall-clock time
        private string Bar(Bars b, int i, int d, bool obj)
        {
            var t = Et(b.OpenTimes[i], "yyyy-MM-dd HH:mm");
            return obj
                ? "{\"t\":\"" + t + "\",\"o\":" + Num(b.OpenPrices[i], d) + ",\"h\":" + Num(b.HighPrices[i], d) + ",\"l\":" + Num(b.LowPrices[i], d) + ",\"c\":" + Num(b.ClosePrices[i], d) + "}"
                : "[\"" + t + "\"," + Num(b.OpenPrices[i], d) + "," + Num(b.HighPrices[i], d) + "," + Num(b.LowPrices[i], d) + "," + Num(b.ClosePrices[i], d) + "]";
        }

        private string Et(DateTime utc, string fmt) =>
            TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(utc, DateTimeKind.Unspecified), _ny).ToString(fmt, CultureInfo.InvariantCulture);

        private static string Num(double v, int d) =>
            double.IsNaN(v) || double.IsInfinity(v) ? "null" : Math.Round(v, d).ToString(CultureInfo.InvariantCulture);

        // write to a temp file, then rename over the old one (the reader never sees a half-written file)
        private static void Swap(string path, string text)
        {
            var tmp = path + ".tmp";
            System.IO.File.WriteAllText(tmp, text);
            try { if (System.IO.File.Exists(path)) System.IO.File.Replace(tmp, path, null); else System.IO.File.Move(tmp, path); }
            catch { if (System.IO.File.Exists(path)) System.IO.File.Delete(path); System.IO.File.Move(tmp, path); }
        }

        private void WriteTrades()
        {
            var inv = CultureInfo.InvariantCulture;
            var sb = new StringBuilder("position_id,symbol,direction,volume_units,entry_time_utc,entry_price,close_time_utc,close_price,pips,gross,commission,swap,net,label,comment\n");
            foreach (var t in History.OrderBy(h => h.ClosingTime))
            {
                sb.Append(t.PositionId).Append(',').Append(t.SymbolName).Append(',').Append(t.TradeType).Append(',')
                  .Append(t.VolumeInUnits.ToString(inv)).Append(',')
                  .Append(t.EntryTime.ToString("yyyy-MM-dd HH:mm:ss", inv)).Append(',').Append(t.EntryPrice.ToString(inv)).Append(',')
                  .Append(t.ClosingTime.ToString("yyyy-MM-dd HH:mm:ss", inv)).Append(',').Append(t.ClosingPrice.ToString(inv)).Append(',')
                  .Append(t.Pips.ToString(inv)).Append(',').Append(t.GrossProfit.ToString(inv)).Append(',')
                  .Append(t.Commissions.ToString(inv)).Append(',').Append(t.Swap.ToString(inv)).Append(',')
                  .Append(t.NetProfit.ToString(inv)).Append(',')
                  .Append(Csv(t.Label)).Append(',').Append(Csv(t.Comment)).Append('\n');
            }
            System.IO.File.WriteAllText(Path.Combine(_dir, "trades.csv"), sb.ToString());
        }

        private static string Csv(string s) => string.IsNullOrEmpty(s) ? "" : "\"" + s.Replace("\"", "\"\"") + "\"";

        private static TimeZoneInfo FindNewYork()
        {
            foreach (var id in new[] { "America/New_York", "Eastern Standard Time" })
                try { return TimeZoneInfo.FindSystemTimeZoneById(id); } catch { }
            throw new InvalidOperationException("New York time zone not found on this computer");
        }
    }
}
