import { useState, useEffect } from 'react'
import Header from './components/Header'
import Hero from './components/Hero'
import NewsForm from './components/NewsForm'
import Results from './components/Results'
import Features from './components/Features'
import Footer from './components/Footer'
import { ThemeProvider } from './context/ThemeContext'

function App() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [showFeatures, setShowFeatures] = useState(true)

  useEffect(() => {
    if (result) {
      setShowFeatures(false)
    }
  }, [result])

  const resetAnalysis = () => {
    setResult(null)
    setTimeout(() => setShowFeatures(true), 300)
  }

  return (
    <ThemeProvider>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800 transition-all duration-500">
        <Header />
        
        <main className="container mx-auto px-4 py-8">
          <div className="max-w-6xl mx-auto">
            <Hero />
            
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mt-12">
              <div className="lg:col-span-2">
                <NewsForm 
                  setResult={setResult} 
                  setLoading={setLoading} 
                  loading={loading} 
                  resetAnalysis={resetAnalysis}
                  hasResult={!!result}
                />
                
                {result && (
                  <div className="animate-fade-in">
                    <Results result={result} />
                  </div>
                )}
              </div>
              
              <div className="lg:col-span-1">
                {showFeatures && (
                  <div className="animate-fade-in">
                    <Features />
                  </div>
                )}
              </div>
            </div>
          </div>
        </main>
        
        <Footer />
      </div>
    </ThemeProvider>
  )
}

export default App