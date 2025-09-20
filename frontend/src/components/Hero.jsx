import { Shield, Brain, Zap } from 'lucide-react'

const Hero = () => {
  return (
    <div className="text-center py-12">
      <h1 className="text-5xl md:text-6xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-purple-600 mb-4">
        TruthGuard
      </h1>
      <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto mb-8">
        Advanced AI-powered fake news detection system. Analyze news content in real-time to identify misinformation.
      </p>
      
      <div className="flex flex-wrap justify-center gap-6 mt-10">
        <div className="flex items-center bg-white dark:bg-gray-800 p-4 rounded-xl shadow-lg">
          <Shield className="text-green-500 mr-3" size={24} />
          <span className="font-medium">95% Accuracy</span>
        </div>
        
        <div className="flex items-center bg-white dark:bg-gray-800 p-4 rounded-xl shadow-lg">
          <Zap className="text-yellow-500 mr-3" size={24} />
          <span className="font-medium">Real-time Analysis</span>
        </div>
        
        <div className="flex items-center bg-white dark:bg-gray-800 p-4 rounded-xl shadow-lg">
          <Brain className="text-purple-500 mr-3" size={24} />
          <span className="font-medium">AI-Powered</span>
        </div>
      </div>
    </div>
  )
}

export default Hero