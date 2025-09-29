// Social Crawler MongoDB Collections Initialization
// This script creates the necessary collections for social media data

// Switch to social_crawler database
db = db.getSiblingDB('social_crawler');

// Social media posts collection
db.createCollection('social_posts', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'platform', 'content', 'author_id'],
            properties: {
                id: { bsonType: 'string' },
                platform: { 
                    bsonType: 'string',
                    enum: ['twitter', 'facebook', 'instagram', 'tiktok', 'youtube', 'linkedin']
                },
                content: { bsonType: 'string' },
                author_id: { bsonType: 'string' },
                author_name: { bsonType: 'string' },
                author_followers: { bsonType: 'int' },
                post_type: { 
                    bsonType: 'string',
                    enum: ['text', 'image', 'video', 'link', 'poll']
                },
                hashtags: { bsonType: 'array' },
                mentions: { bsonType: 'array' },
                engagement: { bsonType: 'object' },
                sentiment_score: { bsonType: 'double' },
                language: { bsonType: 'string' },
                location: { bsonType: 'string' },
                post_date: { bsonType: 'date' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for social_posts collection
db.social_posts.createIndex({ 'id': 1 }, { unique: true });
db.social_posts.createIndex({ 'platform': 1 });
db.social_posts.createIndex({ 'author_id': 1 });
db.social_posts.createIndex({ 'post_type': 1 });
db.social_posts.createIndex({ 'hashtags': 1 });
db.social_posts.createIndex({ 'sentiment_score': 1 });
db.social_posts.createIndex({ 'post_date': 1 });
db.social_posts.createIndex({ 'created_at': 1 });
db.social_posts.createIndex({ 'content': 'text' });

// Product mentions collection
db.createCollection('product_mentions', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'product_id', 'post_id', 'mention_type'],
            properties: {
                id: { bsonType: 'string' },
                product_id: { bsonType: 'string' },
                post_id: { bsonType: 'string' },
                mention_type: { 
                    bsonType: 'string',
                    enum: ['direct', 'indirect', 'hashtag', 'image']
                },
                sentiment: { 
                    bsonType: 'string',
                    enum: ['positive', 'negative', 'neutral']
                },
                sentiment_score: { bsonType: 'double' },
                context: { bsonType: 'string' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for product_mentions collection
db.product_mentions.createIndex({ 'id': 1 }, { unique: true });
db.product_mentions.createIndex({ 'product_id': 1 });
db.product_mentions.createIndex({ 'post_id': 1 });
db.product_mentions.createIndex({ 'mention_type': 1 });
db.product_mentions.createIndex({ 'sentiment': 1 });
db.product_mentions.createIndex({ 'sentiment_score': 1 });
db.product_mentions.createIndex({ 'created_at': 1 });

// Influencers collection
db.createCollection('influencers', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'username', 'platform', 'follower_count'],
            properties: {
                id: { bsonType: 'string' },
                username: { bsonType: 'string' },
                platform: { 
                    bsonType: 'string',
                    enum: ['twitter', 'facebook', 'instagram', 'tiktok', 'youtube', 'linkedin']
                },
                follower_count: { bsonType: 'int' },
                engagement_rate: { bsonType: 'double' },
                category: { bsonType: 'string' },
                location: { bsonType: 'string' },
                bio: { bsonType: 'string' },
                verified: { bsonType: 'bool' },
                contact_info: { bsonType: 'object' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for influencers collection
db.influencers.createIndex({ 'id': 1 }, { unique: true });
db.influencers.createIndex({ 'username': 1 });
db.influencers.createIndex({ 'platform': 1 });
db.influencers.createIndex({ 'follower_count': 1 });
db.influencers.createIndex({ 'engagement_rate': 1 });
db.influencers.createIndex({ 'category': 1 });
db.influencers.createIndex({ 'verified': 1 });
db.influencers.createIndex({ 'created_at': 1 });

// Trending topics collection
db.createCollection('trending_topics', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'topic', 'platform', 'trend_score'],
            properties: {
                id: { bsonType: 'string' },
                topic: { bsonType: 'string' },
                platform: { 
                    bsonType: 'string',
                    enum: ['twitter', 'facebook', 'instagram', 'tiktok', 'youtube', 'linkedin']
                },
                trend_score: { bsonType: 'double' },
                mention_count: { bsonType: 'int' },
                engagement_count: { bsonType: 'int' },
                category: { bsonType: 'string' },
                related_hashtags: { bsonType: 'array' },
                peak_time: { bsonType: 'date' },
                duration_hours: { bsonType: 'int' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for trending_topics collection
db.trending_topics.createIndex({ 'id': 1 }, { unique: true });
db.trending_topics.createIndex({ 'topic': 1 });
db.trending_topics.createIndex({ 'platform': 1 });
db.trending_topics.createIndex({ 'trend_score': 1 });
db.trending_topics.createIndex({ 'category': 1 });
db.trending_topics.createIndex({ 'peak_time': 1 });
db.trending_topics.createIndex({ 'created_at': 1 });

// Social media analytics collection
db.createCollection('social_analytics', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'analytics_type', 'analytics_data'],
            properties: {
                id: { bsonType: 'string' },
                analytics_type: { 
                    bsonType: 'string',
                    enum: ['sentiment', 'engagement', 'reach', 'influence', 'trends']
                },
                analytics_data: { bsonType: 'object' },
                time_period: { bsonType: 'string' },
                confidence_score: { bsonType: 'double' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for social_analytics collection
db.social_analytics.createIndex({ 'id': 1 }, { unique: true });
db.social_analytics.createIndex({ 'analytics_type': 1 });
db.social_analytics.createIndex({ 'time_period': 1 });
db.social_analytics.createIndex({ 'confidence_score': 1 });
db.social_analytics.createIndex({ 'created_at': 1 });

// Crawl logs collection
db.createCollection('crawl_logs', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'platform', 'crawl_type', 'status', 'start_time'],
            properties: {
                id: { bsonType: 'string' },
                platform: { 
                    bsonType: 'string',
                    enum: ['twitter', 'facebook', 'instagram', 'tiktok', 'youtube', 'linkedin']
                },
                crawl_type: { 
                    bsonType: 'string',
                    enum: ['posts', 'mentions', 'influencers', 'trends']
                },
                status: { 
                    bsonType: 'string',
                    enum: ['started', 'in_progress', 'completed', 'failed']
                },
                start_time: { bsonType: 'date' },
                end_time: { bsonType: 'date' },
                items_processed: { bsonType: 'int' },
                items_successful: { bsonType: 'int' },
                items_failed: { bsonType: 'int' },
                error_log: { bsonType: 'array' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for crawl_logs collection
db.crawl_logs.createIndex({ 'id': 1 }, { unique: true });
db.crawl_logs.createIndex({ 'platform': 1 });
db.crawl_logs.createIndex({ 'crawl_type': 1 });
db.crawl_logs.createIndex({ 'status': 1 });
db.crawl_logs.createIndex({ 'start_time': 1 });
db.crawl_logs.createIndex({ 'created_at': 1 });

// Brand mentions collection
db.createCollection('brand_mentions', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'brand_name', 'post_id', 'mention_type'],
            properties: {
                id: { bsonType: 'string' },
                brand_name: { bsonType: 'string' },
                post_id: { bsonType: 'string' },
                mention_type: { 
                    bsonType: 'string',
                    enum: ['direct', 'indirect', 'hashtag', 'image', 'video']
                },
                sentiment: { 
                    bsonType: 'string',
                    enum: ['positive', 'negative', 'neutral']
                },
                sentiment_score: { bsonType: 'double' },
                context: { bsonType: 'string' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for brand_mentions collection
db.brand_mentions.createIndex({ 'id': 1 }, { unique: true });
db.brand_mentions.createIndex({ 'brand_name': 1 });
db.brand_mentions.createIndex({ 'post_id': 1 });
db.brand_mentions.createIndex({ 'mention_type': 1 });
db.brand_mentions.createIndex({ 'sentiment': 1 });
db.brand_mentions.createIndex({ 'sentiment_score': 1 });
db.brand_mentions.createIndex({ 'created_at': 1 });

print('Social Crawler MongoDB collections created successfully');
