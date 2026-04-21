resource "aws_s3_bucket_public_access_block" "bad_bucket" {

  bucket = "example-bucket"

  block_public_acls = false
  block_public_policy = false
  restrict_public_buckets = false

}