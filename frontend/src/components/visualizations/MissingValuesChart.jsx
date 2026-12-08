
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  LabelList,
} from 'recharts'

function MissingValuesChart({ missingValues }) {
  const chartData = Object.entries(missingValues).map(
    ([column, count]) => ({
      column,
      missing: Number(count),
    })
  )

  const maxMissing = Math.max(
    1,
    ...chartData.map((item) => item.missing)
  )

  return (
    <div className="chart-card">
      <div className="chart-heading">
        <h3>Missing Values</h3>
        <p>Missing cells in each column</p>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="column"
            tick={{ fontSize: 11 }}
            interval={0}
          />
          <YAxis
            allowDecimals={false}
            domain={[0, maxMissing + 1]}
          />
          <Tooltip />
          <Bar
            dataKey="missing"
            fill="#ef4444"
            radius={[5, 5, 0, 0]}
          >
            <LabelList dataKey="missing" position="top" />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default MissingValuesChart
