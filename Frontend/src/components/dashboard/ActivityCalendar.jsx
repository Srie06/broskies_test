import { useState, useMemo } from 'react';

const ActivityCalendar = ({ activityData = [], className = "" }) => {
  const [hoveredMonth, setHoveredMonth] = useState(null);
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());

  // Get activity level (0-4) based on count
  const getActivityLevel = (count) => {
    if (count === 0) return 0;
    if (count <= 10) return 1;
    if (count <= 25) return 2;
    if (count <= 50) return 3;
    return 4;
  };

  // Generate monthly data
  const monthlyData = useMemo(() => {
    const months = [
      'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ];

    // Create activity map by month
    const monthlyContributions = {};
    
    activityData.forEach(activity => {
      const date = new Date(activity.date);
      if (date.getFullYear() === selectedYear) {
        const monthKey = date.getMonth(); // 0-11
        monthlyContributions[monthKey] = (monthlyContributions[monthKey] || 0) + (activity.count || 1);
      }
    });

    return months.map((month, index) => ({
      name: month,
      fullName: new Date(selectedYear, index, 1).toLocaleDateString('en-US', { month: 'long' }),
      index,
      count: monthlyContributions[index] || 0,
      level: getActivityLevel(monthlyContributions[index] || 0)
    }));
  }, [activityData, selectedYear]);

  // Get color class based on activity level
  const getActivityColor = (level) => {
    const colors = {
      0: 'bg-gray-100 dark:bg-n-7/50 border-gray-200 dark:border-n-6',
      1: 'bg-green-100 dark:bg-green-900/40 border-green-200 dark:border-green-700/50',
      2: 'bg-green-300 dark:bg-green-700/60 border-green-400 dark:border-green-600',
      3: 'bg-green-500 dark:bg-green-600/80 border-green-600 dark:border-green-500',
      4: 'bg-green-700 dark:bg-green-500 border-green-800 dark:border-green-400'
    };
    return colors[level] || colors[0];
  };

  // Calculate total contributions for the year
  const totalContributions = useMemo(() => {
    return monthlyData.reduce((sum, month) => sum + month.count, 0);
  }, [monthlyData]);

  return (
    <div className={`activity-calendar relative ${className}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h4 className="text-sm font-semibold text-gray-900 dark:text-n-1">
            Monthly Activity
          </h4>
          <p className="text-xs text-gray-600 dark:text-n-3">
            {totalContributions} contributions in {selectedYear}
          </p>
        </div>
        <select
          value={selectedYear}
          onChange={(e) => setSelectedYear(parseInt(e.target.value))}
          className="text-xs bg-transparent border border-gray-300 dark:border-n-6 rounded px-2 py-1 text-gray-700 dark:text-n-3 focus:outline-none focus:border-green-500"
        >
          {[2025, 2024, 2023, 2022, 2021].map(year => (
            <option key={year} value={year}>{year}</option>
          ))}
        </select>
      </div>

      {/* Monthly Grid - Smaller boxes */}
      <div className="grid grid-cols-4 grid-rows-3 gap-1.5 mb-3">
        {monthlyData.map((month) => (
          <div
            key={month.index}
            className={`relative flex flex-col items-center justify-center p-1.5 rounded-md border transition-all duration-200 cursor-pointer hover:scale-105 hover:shadow-md h-8 ${getActivityColor(month.level)}`}
            onMouseEnter={() => setHoveredMonth(month)}
            onMouseLeave={() => setHoveredMonth(null)}
          >
            <div className="text-xs font-semibold text-gray-800 dark:text-n-1 leading-none">
              {month.name}
            </div>
            <div className="text-xs text-gray-600 dark:text-n-3 leading-none">
              {month.count}
            </div>
          </div>
        ))}
      </div>

      {/* Fixed Tooltip */}
      {hoveredMonth && (
        <div className="fixed z-50 px-3 py-2 bg-gray-900 dark:bg-n-6 text-white dark:text-n-1 text-xs rounded-lg shadow-lg pointer-events-none"
             style={{
               left: '50%',
               top: '20%',
               transform: 'translateX(-50%)'
             }}>
          <div className="font-semibold">{hoveredMonth.fullName} {selectedYear}</div>
          <div>{hoveredMonth.count} contributions</div>
        </div>
      )}

      {/* Legend */}
      <div className="flex items-center justify-between text-xs text-gray-500 dark:text-n-4">
        <span>Less active</span>
        <div className="flex items-center gap-1">
          {[0, 1, 2, 3, 4].map(level => (
            <div
              key={level}
              className={`w-3 h-3 rounded border ${getActivityColor(level)}`}
            />
          ))}
        </div>
        <span>More active</span>
      </div>
    </div>
  );
};

export default ActivityCalendar;