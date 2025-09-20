import { BarChart3, Clock, Globe, ShieldCheck } from 'lucide-react'

const Features = () => {
  const features = [
    {
      icon: <BarChart3 size={24} />,
      title: "Advanced Analysis",
      description: "Uses machine learning algorithms to detect patterns indicative of fake news."
    },
    {
      icon: <Clock size={24} />,
      title: "Real-time Results",
      description: "Get instant analysis and confidence scores for any news content."
    },
    {
      icon: <Globe size={24} />,
      title: "Multi-source Verification",
      description: "Cross-references information with reliable sources for accurate results."
    },
    {
      icon: <ShieldCheck size={24} />,
      title: "Trust Score",
      description: "Provides a confidence percentage to help you evaluate the reliability."
    }
  ]

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-6">
      <h2 className="text-2xl font-bold text-gray-800 dark:text-white mb-6">How It Works</h2>
      
      <div className="space-y-4">
        {features.map((feature, index) => (
          <div key={index} className="flex items-start p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
            <div className="text-blue-500 dark:text-blue-400 mr-4 mt-1">
              {feature.icon}
            </div>
            <div>
              <h3 className="font-semibold text-gray-800 dark:text-white">{feature.title}</h3>
              <p className="text-gray-600 dark:text-gray-300 text-sm mt-1">{feature.description}</p>
            </div>
          </div>
        ))}
      </div>
      
      <div className="mt-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
        <p className="text-sm text-blue-700 dark:text-blue-300">
          <strong>Tip:</strong> For best results, paste the full article text rather than just the headline.
        </p>
      </div>
    </div>
  )
}

export default Features