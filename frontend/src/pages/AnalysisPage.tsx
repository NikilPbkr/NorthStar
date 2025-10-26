import { useState, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Header from "@/components/Header";
import Navigation from "@/components/Navigation";

interface AnalysisResult {
  headline: string;
  keywords: string[];
  urls: string[];
  analysis: {
    overall_bias: string;
    bias_breakdown: Record<string, number>;
    summary: string;
  };
}

const AnalysisPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const headline = location.state?.headline;

  useEffect(() => {
    if (headline) {
      analyzeHeadline(headline);
    } else {
      navigate('/');
    }
  }, [headline, navigate]);

  const analyzeHeadline = async (headlineText: string) => {
    try {
      setLoading(true);
      const response = await fetch('/api/headline/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ headline: headlineText })
      });
      if (!response.ok) throw new Error('Failed to analyze headline');
      const data = await response.json();
      setAnalysis(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const getBiasColor = (bias: string) => {
    switch (bias.toLowerCase()) {
      case 'left':
        return 'text-blue-500';
      case 'right':
        return 'text-red-500';
      case 'center':
        return 'text-green-500';
      default:
        return 'text-gray-500';
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto max-w-7xl">
        <Header />
        
        <div className="border-t border-border mb-6" />
        
        <Navigation />
        
        <div className="border-t border-border mb-8" />
        
        <div className="px-4 pb-12">
          <div className="max-w-6xl mx-auto">
            <h2 className="text-3xl font-bold text-center mb-8">
              Analysis: {headline}
            </h2>
            
            {loading && (
              <div className="flex items-center justify-center py-20">
                <div className="flex items-center gap-3">
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                </div>
                <p className="text-muted-foreground ml-4">Analyzing headline...</p>
              </div>
            )}
            
            {error && (
              <div className="flex items-center justify-center py-20">
                <p className="text-red-500">Error: {error}</p>
              </div>
            )}
            
            {!loading && !error && analysis && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Unbiased Summary */}
                <div className="bg-panel rounded-3xl p-8 shadow-xl">
                  <h3 className="text-2xl font-bold mb-6 text-center">Analysis Results</h3>
                  
                  {analysis.analysis.error ? (
                    <div className="text-center py-8">
                      <p className="text-red-500 mb-4">Analysis Error:</p>
                      <p className="text-muted-foreground">{analysis.analysis.error}</p>
                      <p className="text-sm text-muted-foreground mt-4">
                        This might be due to missing API keys or network issues.
                      </p>
                    </div>
                  ) : (
                    <>
                      <div className="prose prose-invert max-w-none">
                        <p className="text-lg leading-relaxed text-panel-foreground">
                          {analysis.analysis.unbiased_summary || "Summary not available"}
                        </p>
                      </div>
                      
                      <div className="mt-8">
                        <h4 className="text-lg font-semibold mb-4">Generated Keywords:</h4>
                        <div className="flex flex-wrap gap-2">
                          <span className="px-3 py-1 bg-secondary rounded-full text-sm">
                            {analysis.keywords}
                          </span>
                        </div>
                      </div>
                    </>
                  )}
                </div>
                
                {/* Bias Analysis */}
                <div className="bg-panel rounded-3xl p-8 shadow-xl">
                  <h3 className="text-2xl font-bold mb-6 text-center">Bias Analysis</h3>
                  
                  {analysis.analysis.error ? (
                    <div className="text-center py-8">
                      <p className="text-muted-foreground">
                        Bias analysis could not be completed due to the error above.
                      </p>
                    </div>
                  ) : (
                    <>
                      <div className="mb-8">
                        <div className="flex items-center justify-between mb-4">
                          <h4 className="text-lg font-semibold">Individual Article Analysis:</h4>
                          <span className="text-xs text-muted-foreground">← Scroll to view all sources →</span>
                        </div>
                        {analysis.analysis.individual_reports ? (
                          <div className="overflow-x-auto scrollbar-thin scrollbar-thumb-gray-400 scrollbar-track-gray-200 hover:scrollbar-thumb-gray-500">
                            <div className="flex gap-4 pb-4" style={{ minWidth: 'max-content' }}>
                              {analysis.analysis.individual_reports.map((report, index) => (
                                <div key={index} className="border border-border rounded-lg p-4 min-w-[300px] max-w-[300px] flex-shrink-0">
                                  <div className="flex items-center justify-between mb-3">
                                    <span className="text-sm font-medium text-muted-foreground">
                                      Source {index + 1}
                                    </span>
                                    <span className="text-sm font-medium">
                                      {report.bias_score > 0 ? '+' : ''}{report.bias_score.toFixed(1)}
                                    </span>
                                  </div>
                                  
                                  {/* Visual Bias Bar */}
                                  <div className="mb-4">
                                    <div className="w-full bg-gray-200 rounded-full h-3 relative overflow-hidden">
                                      {/* Center line */}
                                      <div className="absolute top-0 left-1/2 w-0.5 h-full bg-gray-400 transform -translate-x-1/2 z-10" />
                                      
                                      {/* Bias fill bar */}
                                      {Math.abs(report.bias_score) > 0 && (
                                        <div 
                                          className={`h-full transition-all duration-500 ${
                                            report.bias_score < -0.3 ? 'bg-blue-500' :
                                            report.bias_score > 0.3 ? 'bg-red-500' :
                                            'bg-green-500'
                                          }`}
                                          style={{ 
                                            width: `${Math.abs(report.bias_score) * 50}%`,
                                            marginLeft: report.bias_score < 0 
                                              ? `${50 - Math.abs(report.bias_score) * 50}%` 
                                              : '50%'
                                          }}
                                        />
                                      )}
                                    </div>
                                    <div className="flex justify-between text-xs text-muted-foreground mt-1">
                                      <span>Left</span>
                                      <span>Center</span>
                                      <span>Right</span>
                                    </div>
                                  </div>
                                  
                                  <p className="text-sm text-muted-foreground leading-relaxed mb-3">
                                    {report.justification}
                                  </p>
                                  <div>
                                    <a 
                                      href={report.url} 
                                      target="_blank" 
                                      rel="noopener noreferrer"
                                      className="text-xs text-accent hover:underline truncate block"
                                    >
                                      {report.url}
                                    </a>
                                  </div>
                                </div>
                              ))}
                            </div>
                          </div>
                        ) : (
                          <p className="text-muted-foreground">Bias analysis not available</p>
                        )}
                      </div>
                    </>
                  )}
                  
                  <div>
                    <h4 className="text-lg font-semibold mb-4">Sources Analyzed:</h4>
                    <div className="space-y-2">
                      {analysis.urls && analysis.urls.length > 0 ? (
                        analysis.urls.map((url, index) => (
                          <div key={index} className="text-sm text-muted-foreground truncate">
                            {url}
                          </div>
                        ))
                      ) : (
                        <p className="text-muted-foreground">No sources available</p>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisPage;

