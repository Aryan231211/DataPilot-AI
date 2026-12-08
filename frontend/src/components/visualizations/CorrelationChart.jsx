
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts'

function CorrelationChart({ correlations }) {
  const chartData = Object.entries(correlations).map(
    ([pair, value]) => ({
      pair,
      correlation: Number(value.toFixed(3)),
    })
  )

  return (
    <div className="chart-card">
      <div className="chart-heading">
        <h3>Correlation Analysis</h3>
        <p>Relationships between numerical columns</p>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="pair"
            tick={{ fontSize: 11 }}
            interval={0}
            angle={-15}
            textAnchor="end"
            height={60}
          />
          <YAxis domain={[-1, 1]} />
          <Tooltip />
          <ReferenceLine y={0} stroke="#64748b" />
          <Bar
            dataKey="correlation"
            fill="#f59e0b"
            radius={[5, 5, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default CorrelationChart
