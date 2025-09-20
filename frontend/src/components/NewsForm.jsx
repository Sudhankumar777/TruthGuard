import { useState } from 'react'
import axios from 'axios'
import { Loader2, Search, RotateCcw } from 'lucide-react'

const NewsForm = ({ setResult, setLoading, loading, resetAnalysis, hasResult }) => {
  const [text, setText] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!text.trim()) return

    setLoading(true)
    try {
      const response = await axios.post('http://localhost:8000/predict', {
        text: text
      })
      setResult(response.data)
    } catch (error) {
      console.error('Error predicting news:', error)
      alert('Error analyzing news. Please make sure the backend server is running on port 8000.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-6 transition-all duration-300 hover:shadow-2xl">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white">Analyze News Content</h2>
        {hasResult && (
          <button
            onClick={resetAnalysis}
            className="flex items-center text-sm text-blue-500 hover:text-blue-600 dark:text-blue-400 dark:hover:text-blue-300"
          >
            <RotateCcw size={16} className="mr-1" />
            New Analysis
          </button>
        )}
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="news-text" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Paste news content to analyze
          </label>
          <textarea
            id="news-text"
            rows="8"
            className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white resize-none transition-all duration-200"
            placeholder="Paste the news article content here..."
            value={text}
            onChange={(e) => setText(e.target.value)}
            required
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            {text.length} characters • {text.split(/\s+/).filter(Boolean).length} words
          </p>
        </div>
        
        <button
          type="submit"
          disabled={loading || !text.trim()}
          className="w-full bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600 disabled:opacity-50 text-white font-medium py-3 px-4 rounded-lg flex items-center justify-center transition-all duration-200 shadow-md hover:shadow-lg"
        >
          {loading ? (
            <>
              <Loader2 size={20} className="animate-spin mr-2" />
              Analyzing...
            </>
          ) : (
            <>
              <Search size={20} className="mr-2" />
              Analyze News
            </>
          )}
        </button>
        
        <p className="text-sm text-gray-500 dark:text-gray-400 text-center">
          Our AI model analyzes text patterns to detect potential misinformation.
        </p>
      </form>
    </div>
  )
}

export default NewsForm