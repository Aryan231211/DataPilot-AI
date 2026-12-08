
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'

function HistogramChart({ column, histogram }) {
  const chartData = histogram.map((bin) => ({
    range: `${Number(bin.bin_start.toFixed(2))} - ${Number(bin.bin_end.toFixed(2))}`,
    count: bin.count,
  }))

  return (
    <div className="chart-card">
      <div className="chart-heading">
        <h3>{column}</h3>
        <p>Numerical distribution</p>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="range"
            tick={{ fontSize: 10 }}
            angle={-25}
            textAnchor="end"
            height={65}
          />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Bar
            dataKey="count"
            fill="#6366f1"
            radius={[5, 5, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default HistogramChart
