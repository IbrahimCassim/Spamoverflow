using Microsoft.EntityFrameworkCore;
using Npgsql.EntityFrameworkCore.PostgreSQL;
using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace Models
{
    public class Email
    {

        [Key]
        public int DbId { get; set; }
        public string? customer_id { get; set; }
        //public string? id { get; set; }
        public string? created_at { get; set; }
        public string? updated_at { get; set; }
        public Contents? contents { get; set; }
        public string? status { get; set; }
        //public string? status { get; set; }
        public bool? malicious { get; set; }
        public string[]? domains { get; set; }
        public MetaData? metadata { get; set; }
    }

    //[NotMapped]
    public partial class MetaData
    {
        public int ID { get; set; }
        public string? spamhammer { get; set; }

    }

    //[NotMapped]
    [JsonSerializable]
    public partial class Contents
    {
        public int ID {  get; set; }
        public string? to { get; set; }
        public string? from { get; set; }
        public string? subject { get; set; }
        public string? body { get; set; }
    }

    class EmailDb : DbContext 
    {
        public EmailDb(DbContextOptions<EmailDb> options)
            : base(options) { }
        protected override void OnConfiguring(DbContextOptionsBuilder optionsBuilder)
            => optionsBuilder.UseNpgsql(Environment.GetEnvironmentVariable("DB_CONN_BUILDER"));
        //public EmailDb()
        //    : base(Environment.GetEnvironmentVariable("DB_CONN_BUILDER")) { }

        public DbSet<Email> Emails => Set<Email>();

    }

}