

const RepoPage = () => {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold text-n-1 dark:text-white mb-6">Repository Scanner</h1>
      
      <div className="bg-n-8 dark:bg-gray-800 rounded-lg shadow-md p-6 border border-n-6 dark:border-gray-700">
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-color-1 to-color-2 rounded-full flex items-center justify-center">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7" />
              </svg>
            </div>
            <div className="text-n-1 dark:text-white text-xl font-semibold mb-2">Repository Scanner Coming Soon</div>
            <p className="text-n-3 dark:text-gray-400 max-w-md mx-auto">
              This section will provide advanced repository scanning and analysis capabilities. 
              Stay tuned for detailed insights into your code quality, security, and performance metrics.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RepoPage;