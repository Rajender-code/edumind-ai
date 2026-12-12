
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip
} from "recharts";

function LearningChart({ statistics }) {
  const data = [
    {
      name: "Enrollments",
      value: statistics.total_enrollments ?? 0
    },
    {
      name: "Active",
      value: statistics.active_enrollments ?? 0
    },
    {
      name: "Completed",
      value: statistics.completed_enrollments ?? 0
    },
    {
      name: "Passed",
      value: statistics.passed_assessments ?? 0
    }
  ];

  return (
    <div className="card border-0 shadow-sm rounded-4 p-4">
      <h5 className="fw-bold mb-4">
        Learning Analytics
      </h5>

      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />

          <XAxis dataKey="name" />

          <YAxis allowDecimals={false} />

          <Tooltip />

          <Bar
            dataKey="value"
            fill="#0d6efd"
            radius={[8, 8, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default LearningChart;
