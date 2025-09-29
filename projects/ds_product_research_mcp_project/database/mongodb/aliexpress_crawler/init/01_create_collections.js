// AliExpress Crawler MongoDB Collections Initialization
// This script creates the necessary collections for AliExpress product data

// Switch to aliexpress_crawler database
db = db.getSiblingDB('aliexpress_crawler');

// Products collection
db.createCollection('products', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'title', 'price', 'category'],
            properties: {
                id: { bsonType: 'string' },
                title: { bsonType: 'string' },
                description: { bsonType: 'string' },
                price: { bsonType: 'double' },
                currency: { bsonType: 'string' },
                category: { bsonType: 'string' },
                subcategory: { bsonType: 'string' },
                brand: { bsonType: 'string' },
                images: { bsonType: 'array' },
                variants: { bsonType: 'array' },
                specifications: { bsonType: 'object' },
                shipping_info: { bsonType: 'object' },
                seller_info: { bsonType: 'object' },
                ratings: { bsonType: 'object' },
                reviews: { bsonType: 'array' },
                availability: { bsonType: 'string' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for products collection
db.products.createIndex({ 'id': 1 }, { unique: true });
db.products.createIndex({ 'title': 'text', 'description': 'text' });
db.products.createIndex({ 'category': 1 });
db.products.createIndex({ 'subcategory': 1 });
db.products.createIndex({ 'brand': 1 });
db.products.createIndex({ 'price': 1 });
db.products.createIndex({ 'availability': 1 });
db.products.createIndex({ 'created_at': 1 });
db.products.createIndex({ 'updated_at': 1 });

// Sellers collection
db.createCollection('sellers', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'name', 'rating'],
            properties: {
                id: { bsonType: 'string' },
                name: { bsonType: 'string' },
                rating: { bsonType: 'double' },
                total_products: { bsonType: 'int' },
                response_rate: { bsonType: 'double' },
                response_time: { bsonType: 'string' },
                location: { bsonType: 'string' },
                store_info: { bsonType: 'object' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for sellers collection
db.sellers.createIndex({ 'id': 1 }, { unique: true });
db.sellers.createIndex({ 'name': 1 });
db.sellers.createIndex({ 'rating': 1 });
db.sellers.createIndex({ 'location': 1 });
db.sellers.createIndex({ 'created_at': 1 });

// Categories collection
db.createCollection('categories', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'name', 'parent_id'],
            properties: {
                id: { bsonType: 'string' },
                name: { bsonType: 'string' },
                parent_id: { bsonType: 'string' },
                level: { bsonType: 'int' },
                product_count: { bsonType: 'int' },
                avg_price: { bsonType: 'double' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for categories collection
db.categories.createIndex({ 'id': 1 }, { unique: true });
db.categories.createIndex({ 'name': 1 });
db.categories.createIndex({ 'parent_id': 1 });
db.categories.createIndex({ 'level': 1 });

// Product reviews collection
db.createCollection('product_reviews', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'product_id', 'rating', 'review_text'],
            properties: {
                id: { bsonType: 'string' },
                product_id: { bsonType: 'string' },
                rating: { bsonType: 'int' },
                review_text: { bsonType: 'string' },
                reviewer_name: { bsonType: 'string' },
                reviewer_country: { bsonType: 'string' },
                review_date: { bsonType: 'date' },
                helpful_votes: { bsonType: 'int' },
                images: { bsonType: 'array' },
                created_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for product_reviews collection
db.product_reviews.createIndex({ 'id': 1 }, { unique: true });
db.product_reviews.createIndex({ 'product_id': 1 });
db.product_reviews.createIndex({ 'rating': 1 });
db.product_reviews.createIndex({ 'review_date': 1 });
db.product_reviews.createIndex({ 'created_at': 1 });

// Product trends collection
db.createCollection('product_trends', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'product_id', 'trend_type', 'trend_data'],
            properties: {
                id: { bsonType: 'string' },
                product_id: { bsonType: 'string' },
                trend_type: { 
                    bsonType: 'string',
                    enum: ['price', 'popularity', 'availability', 'rating']
                },
                trend_data: { bsonType: 'array' },
                confidence_score: { bsonType: 'double' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for product_trends collection
db.product_trends.createIndex({ 'id': 1 }, { unique: true });
db.product_trends.createIndex({ 'product_id': 1 });
db.product_trends.createIndex({ 'trend_type': 1 });
db.product_trends.createIndex({ 'confidence_score': 1 });
db.product_trends.createIndex({ 'created_at': 1 });

// Crawl logs collection
db.createCollection('crawl_logs', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'crawl_type', 'status', 'start_time'],
            properties: {
                id: { bsonType: 'string' },
                crawl_type: { 
                    bsonType: 'string',
                    enum: ['products', 'sellers', 'categories', 'reviews']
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
db.crawl_logs.createIndex({ 'crawl_type': 1 });
db.crawl_logs.createIndex({ 'status': 1 });
db.crawl_logs.createIndex({ 'start_time': 1 });
db.crawl_logs.createIndex({ 'created_at': 1 });

// Product analytics collection
db.createCollection('product_analytics', {
    validator: {
        $jsonSchema: {
            bsonType: 'object',
            required: ['id', 'product_id', 'analytics_type', 'analytics_data'],
            properties: {
                id: { bsonType: 'string' },
                product_id: { bsonType: 'string' },
                analytics_type: { 
                    bsonType: 'string',
                    enum: ['popularity', 'pricing', 'competition', 'seasonality']
                },
                analytics_data: { bsonType: 'object' },
                confidence_score: { bsonType: 'double' },
                created_at: { bsonType: 'date' },
                updated_at: { bsonType: 'date' }
            }
        }
    }
});

// Create indexes for product_analytics collection
db.product_analytics.createIndex({ 'id': 1 }, { unique: true });
db.product_analytics.createIndex({ 'product_id': 1 });
db.product_analytics.createIndex({ 'analytics_type': 1 });
db.product_analytics.createIndex({ 'confidence_score': 1 });
db.product_analytics.createIndex({ 'created_at': 1 });

print('AliExpress Crawler MongoDB collections created successfully');
