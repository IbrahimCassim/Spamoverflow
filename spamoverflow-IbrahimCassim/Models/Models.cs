using Microsoft.EntityFrameworkCore;
using Npgsql.EntityFrameworkCore.PostgreSQL;

namespace Models
{
    public class Email
    {
        public string? customer_id { get; set; }
        public string id { get; set; }
        public string? created_at { get; set; }
        public string? updated_at { get; set; }
        public Contents? contents { get; set; }
        public string? status { get; set; }
        public bool? malicious { get; set; }
        public string[] domains { get; set; }
        public MetaData? metadata { get; set; }
    }

    public class MetaData
    {
        public string? spamhammer { get; set; }

    }

    public class Contents
    {
        public string? to { get; set; }
        public string? from { get; set; }
        public string? subject { get; set; }
        public string? body { get; set; }
    }

    class EmailDb : DbContext 
    {
        public EmailDb(DbContextOptions<EmailDb> options)
            : base(options) { }

        public DbSet<Email> Emails => Set<Email>();
    }

}