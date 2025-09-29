// Market Analyst MongoDB Collections Initialization
// This script creates the necessary collections for market analysis

// Switch to market_analyst database
db = db.getSiblingDB('market_analyst');

// Market data collection
db.createCollection('markets', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'name', 'category', 'region'],
            properties: {
                id: { bsonType: 'string' },
                name: { bsonType: 'string' },
                category: { bsonType: 'string' },
                region: { bsonType: 'string' },
                size: { 
                    bsonType: 'string',
                    enum: ['small', 'medium', 'large']
                },
                growth_rate: { bsonType: 'double' },
                competition_level: { 
                    bsonType: 'string',
                    enum: ['low', 'medium', 'high']
                },
                profit_potential: { bsonType: 'double' },
                status: { 
                    bsonType: 'string',
                    enum: ['active', 'inactive']
                },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for markets collection
db.markets.createIndex({ 'id': 1 }, { unique: true });
db.markets.createIndex({ 'category': 1 });
db.markets.createIndex({ 'region': 1 });
db.markets.createIndex({ 'size': 1 });
db.markets.createIndex({ 'status': 1 });
db.markets.createIndex({ 'created_at': 1 });

// Market analysis collection
db.createCollection('market_analysis', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'market_id', 'analysis_type'],
            properties: {
                id: { bsonType: 'string' },
                market_id: { bsonType: 'string' },
                analysis_type: { 
                    bsonType: 'string',
                    enum: ['demand', 'competition', 'pricing', 'trends', 'forecast']
                },
                analysis_data: { bsonType: 'object' },
                confidence_score: { bsonType: 'double' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for market_analysis collection
db.market_analysis.createIndex({ 'id': 1 }, { unique: true });
db.market_analysis.createIndex({ 'market_id': 1 });
db.market_analysis.createIndex({ 'analysis_type': 1 });
db.market_analysis.createIndex({ 'confidence_score': 1 });
db.market_analysis.createIndex({ 'created_at': 1 });

// Market trends collection
db.createCollection('market_trends', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'market_id', 'trend_name', 'trend_type'],
            properties: {
                id: { bsonType: 'string' },
                market_id: { bsonType: 'string' },
                trend_name: { bsonType: 'string' },
                trend_type: { 
                    bsonType: 'string',
                    enum: ['seasonal', 'cyclical', 'growth', 'decline']
                },
                trend_data: { bsonType: 'array' },
                confidence_score: { bsonType: 'double' },
                start_date: { bsonType: 'date' },
                end_date: { bsonType: 'date' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for market_trends collection
db.market_trends.createIndex({ 'id': 1 }, { unique: true });
db.market_trends.createIndex({ 'market_id': 1 });
db.market_trends.createIndex({ 'trend_type': 1 });
db.market_trends.createIndex({ 'confidence_score': 1 });
db.market_trends.createIndex({ 'start_date': 1 });
db.market_trends.createIndex({ 'end_date': 1 });

// Market competitors collection
db.createCollection('market_competitors', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'market_id', 'competitor_name'],
            properties: {
                id: { bsonType: 'string' },
                market_id: { bsonType: 'string' },
                competitor_name: { bsonType: 'string' },
                market_share: { bsonType: 'double' },
                pricing_strategy: { bsonType: 'string' },
                strengths: { bsonType: 'array' },
                weaknesses: { bsonType: 'array' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for market_competitors collection
db.market_competitors.createIndex({ 'id': 1 }, { unique: true });
db.market_competitors.createIndex({ 'market_id': 1 });
db.market_competitors.createIndex({ 'competitor_name': 1 });
db.market_competitors.createIndex({ 'market_share': 1 });

// Market insights collection
db.createCollection('market_insights', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'market_id', 'insight_type', 'insight_text'],
            properties: {
                id: { bsonType: 'string' },
                market_id: { bsonType: 'string' },
                insight_type: { 
                    bsonType: 'string',
                    enum: ['opportunity', 'threat', 'trend', 'recommendation']
                },
                insight_text: { bsonType: 'string' },
                confidence_score: { bsonType: 'double' },
                impact_level: { 
                    bsonType: 'string',
                    enum: ['low', 'medium', 'high', 'critical']
                },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for market_insights collection
db.market_insights.createIndex({ 'id': 1 }, { unique: true });
db.market_insights.createIndex({ 'market_id': 1 });
db.market_insights.createIndex({ 'insight_type': 1 });
db.market_insights.createIndex({ 'confidence_score': 1 });
db.market_insights.createIndex({ 'impact_level': 1 });
db.market_insights.createIndex({ 'created_at': 1 });

// Market forecasts collection
db.createCollection('market_forecasts', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'market_id', 'forecast_type', 'forecast_data'],
            properties: {
                id: { bsonType: 'string' },
                market_id: { bsonType: 'string' },
                forecast_type: { 
                    bsonType: 'string',
                    enum: ['demand', 'pricing', 'competition', 'growth']
                },
                forecast_data: { bsonType: 'array' },
                confidence_interval: { bsonType: 'object' },
                model_version: { bsonType: 'string' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for market_forecasts collection
db.market_forecasts.createIndex({ 'id': 1 }, { unique: true });
db.market_forecasts.createIndex({ 'market_id': 1 });
db.market_forecasts.createIndex({ 'forecast_type': 1 });
db.market_forecasts.createIndex({ 'created_at': 1 });

print('Market Analyst MongoDB collections created successfully');
